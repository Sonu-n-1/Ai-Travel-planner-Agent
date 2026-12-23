"""Free data tools used by the agent."""
import json
from datetime import date, timedelta

import requests
from ddgs import DDGS

def get_json(url, **params):
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()


def find_place(destination: str):
    """Look up a destination such as "Jaipur" or "Paris, France". Returns None if not found."""
    name, _, country = (p.strip() for p in destination.partition(","))
    if not name:
        return None
    data = get_json("https://geocoding-api.open-meteo.com/v1/search", name=name, count=10)
    for p in data.get("results", []):
        if not country or country.lower() in p.get("country", "").lower():
            return p
    return None


def web_search(query: str) -> str:
    """Search the web for attractions, food, transport, ticket prices or hotel costs.

    Args:
        query: What to search for, including the destination name.
    """
    try:
        results = DDGS().text(query, max_results=5)
        return "\n\n".join(
            f"{r.get('title', '')}\n{r.get('body', '')[:300]}\n{r.get('href', '')}" for r in results
        ) or "No results."
    except Exception as e:
        return f"Search unavailable: {e}"


def get_weather(latitude: float, longitude: float, start_date: str, days: int) -> str:
    """Get the daily weather forecast. Only works for dates within the next 16 days.

    Args:
        latitude: Latitude of the destination.
        longitude: Longitude of the destination.
        start_date: First day of the trip, as YYYY-MM-DD.
        days: Number of days in the trip.
    """
    try:
        start = date.fromisoformat(start_date)
        last = date.today() + timedelta(days=15)
        if start < date.today() or start > last:
            return "No forecast for these dates. Describe the usual season instead and say so."
        end = min(start + timedelta(days=int(days) - 1), last)
        data = get_json(
            "https://api.open-meteo.com/v1/forecast",
            latitude=latitude, longitude=longitude, timezone="auto",
            start_date=start.isoformat(), end_date=end.isoformat(),
            daily="temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        )
        return json.dumps(data["daily"])
    except Exception as e:
        return f"Weather unavailable: {e}"


def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert money between currencies using recent exchange rates.

    Args:
        amount: Amount to convert.
        from_currency: 3-letter code such as INR.
        to_currency: 3-letter code such as EUR.
    """
    try:
        base, target = from_currency.upper(), to_currency.upper()
        if base == target:
            return f"{amount} {base}"
        data = get_json("https://api.frankfurter.dev/v1/latest", base=base, symbols=target)
        return f"{amount} {base} = {float(amount) * data['rates'][target]:.2f} {target} (rate date {data['date']})"
    except Exception as e:
        return f"Conversion unavailable: {e}"


TOOLS = {f.__name__: f for f in (web_search, get_weather, convert_currency)}
