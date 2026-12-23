"""Web app. Run with: python app.py"""
import os
import tempfile
from datetime import date, timedelta

import gradio as gr

from planner.fast import research, stream_plan
from planner.tools import find_place


def respond(messages, header=""):
    """Stream the plan to the page, then offer it as a download."""
    text = ""
    try:
        for text in stream_plan(messages):
            yield header + text, messages, None
    except Exception as e:
        raise gr.Error(f"The model failed: {e}. Check Ollama, or your Gemini key and internet.")
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
    yield header + text, messages, f.name


def create_plan(destination, start, days, budget, currency, interests):
    try:
        start_date = date.fromisoformat(start.strip())
    except ValueError:
        raise gr.Error("Use the date format YYYY-MM-DD.")
    if start_date < date.today():
        raise gr.Error("The start date is in the past.")
    if not days or not 1 <= days <= 30 or days != int(days):
        raise gr.Error("Days must be a whole number from 1 to 30.")
    if not budget or budget <= 0:
        raise gr.Error("Budget must be more than zero.")
    try:
        place = find_place(destination)
    except Exception as e:
        raise gr.Error(f"Could not check the destination: {e}")
    if not place:
        raise gr.Error("Destination not found. Try 'City, Country'.")
    found = ", ".join(filter(None, [place["name"], place.get("admin1"), place.get("country")]))
    header = f"**Destination found:** {found}\n\n"
    yield header + "Searching the web and checking the weather...", [], None
    messages = research(found, start_date, int(days), budget, currency, interests, place)
    yield header + "Research done. The model is starting to write...", [], None
    yield from respond(messages, header)


def change_plan(change, messages):
    if not messages:
        raise gr.Error("Create a plan first.")
    if not change.strip():
        raise gr.Error("Type what you want to change.")
    yield from respond(messages + [{"role": "user", "content": change}])


ENGINE = "Gemini (cloud)" if os.getenv("GEMINI_API_KEY") else "Ollama (on this computer)"

with gr.Blocks(title="AI Travel Planner") as demo:
    gr.Markdown("# AI Travel Planner\nAn AI travel agent. Check prices and opening hours before you travel.")
    gr.Markdown(f"**Model running on:** {ENGINE}")
    history = gr.State([])
    with gr.Row():
        with gr.Column(scale=1):
            destination = gr.Textbox(label="Destination", placeholder="Jaipur, India")
            start = gr.Textbox(label="Start date (YYYY-MM-DD)", value=str(date.today() + timedelta(days=7)))
            days = gr.Number(label="Days", value=3, precision=None)
            budget = gr.Number(label="Total budget", value=20000)
            currency = gr.Dropdown(["INR", "USD", "EUR", "GBP", "JPY", "AUD", "SGD"], value="INR", label="Currency")
            interests = gr.Textbox(label="Interests", placeholder="forts, street food")
            plan_button = gr.Button("Plan my trip", variant="primary")
            stop_button = gr.Button("Stop", variant="stop")
        with gr.Column(scale=2):
            output = gr.Markdown("Your plan will appear here. It can take a few minutes.")
            change = gr.Textbox(label="Change the plan", placeholder="Make day 2 more relaxed")
            change_button = gr.Button("Update plan")
            download = gr.File(label="Download plan")

    outputs = [output, history, download]
    gr.Examples(
        [["Jaipur, India", 3, 20000, "forts, street food"],
         ["Gokarna, India", 3, 15000, "beaches, temples"],
         ["Mysuru, India", 2, 10000, "palaces, local food"]],
        [destination, days, budget, interests],
    )

    planning = plan_button.click(create_plan, [destination, start, days, budget, currency, interests], outputs)
    changing = change_button.click(change_plan, [change, history], outputs)
    stop_button.click(None, None, None, cancels=[planning, changing])

if __name__ == "__main__":
    demo.launch(inbrowser=True)
