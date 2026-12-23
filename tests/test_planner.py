from datetime import date
from types import SimpleNamespace as NS

from planner import agent, tools


def test_find_place_filters_by_country(monkeypatch):
    results = [{"name": "Paris", "country": "United States"}, {"name": "Paris", "country": "France"}]
    monkeypatch.setattr(tools, "get_json", lambda *a, **k: {"results": results})
    assert tools.find_place("Paris, France")["country"] == "France"
    assert tools.find_place("   ") is None


def test_weather_rejects_past_dates():
    assert "No forecast" in tools.get_weather(0, 0, "2000-01-01", 3)


def test_same_currency_needs_no_request():
    assert tools.convert_currency(10, "inr", "INR") == "10 INR"


def test_agent_runs_tool_then_answers(monkeypatch):
    call = NS(function=NS(name="web_search", arguments={"query": "x"}))
    replies = iter([NS(content="", tool_calls=[call]), NS(content="PLAN", tool_calls=None)])
    monkeypatch.setattr(agent.ollama, "chat", lambda **k: NS(message=next(replies)))
    monkeypatch.setitem(agent.TOOLS, "web_search", lambda query: "result")
    messages = agent.new_trip("Jaipur", date.today(), 2, 100, "INR", "", {"latitude": 1, "longitude": 2})
    assert agent.run_agent(messages) == "PLAN"


def test_empty_reply_is_an_error(monkeypatch):
    import pytest
    from planner import fast
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(fast, "ollama_chunks", lambda m: iter([""]))
    with pytest.raises(RuntimeError):
        list(fast.stream_plan([]))


def test_fast_mode_streams_and_saves_reply(monkeypatch):
    from planner import fast
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    chunks = [NS(message=NS(content="Day ")), NS(message=NS(content="1"))]
    monkeypatch.setattr(fast.ollama, "chat", lambda **k: iter(chunks))
    monkeypatch.setattr(fast, "pick_model", lambda: "test")
    messages = []
    assert list(fast.stream_plan(messages)) == ["Day ", "Day 1"]
    assert messages[-1]["content"] == "Day 1"
