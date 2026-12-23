# AI Travel Planner Agent

## Project description
AI Travel Planner is an AI agent that builds a day-by-day travel plan from your destination, dates, budget and interests. The language model runs on your own laptop with [Ollama](https://ollama.com), with no API key or usage fees. The web app can optionally use the Gemini free tier for speed.

## Features
- Web app (Gradio) and Jupyter notebook
- Fast streamed planning, plus an agent mode in the notebook
- Web search, weather forecast and currency conversion
- Follow-up changes ("make day 2 more relaxed")
- Plan download as a Markdown file
- Stop button and one-click example trips
- Warnings for failed searches or cut-off plans
- Automated tests with GitHub Actions

## Architecture
```mermaid
flowchart TD
    U[User] --> UI["Web app: app.py"]
    UI --> F["Fast mode: planner/fast.py"]
    F --> T["Tools: search and weather"]
    F --> M["Local model in Ollama"]
    M -->|streamed plan| UI
```

| Part | Technology | Job |
|---|---|---|
| Interface | Gradio | Takes trip details and shows the plan |
| Agent | Python, `ollama` library | Researches, calls the model and keeps history |
| Model | Qwen 3.5 (local) | Writes the plan |
| Tools | `ddgs`, `requests` | Get live data |

## How it works
**Web app (fast mode):** `planner/fast.py` takes the confirmed destination, runs three web searches and the weather forecast in parallel, then calls the local model once and shows the plan as it is written. Follow-up changes reuse the history.

**Notebook (agent mode):** the model chooses which tools to call, in a loop of up to 8 rounds, through `planner/agent.py`. This is more flexible but much slower.

## Project structure
```
ai-travel-planner/
├── app.py                  # Web app
├── planner/
│   ├── fast.py             # Fast streamed mode (web app)
│   ├── agent.py            # Agent loop (notebook)
│   └── tools.py            # Search, weather, currency, places
├── notebooks/              # Notebook version
├── tests/test_planner.py   # Tests with a simulated model
├── .github/workflows/      # Runs tests on GitHub
└── requirements.txt        # Python packages
```

## How to run (step by step)
You need Python 3.10 or newer, an internet connection and about 8 GB of RAM or more.

**1. Install Ollama** from https://ollama.com/download and open it.

**2. Download a model.**
```bash
ollama pull qwen3.5:4b
```
For speed or 8 GB RAM, pull `qwen3.5:2b` instead. The web app prefers it when installed.

**3. Get the project** and open a terminal in its folder.
```bash
git clone https://github.com/Sonu-n-1/Ai-Travel-planner-Agent.git
cd Ai-Travel-planner-Agent
```

**4. Create a virtual environment.**

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
macOS or Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**5. Install the packages.**
```bash
pip install -r requirements.txt
```

**6. If you downloaded a different model, tell the app.**

Windows (PowerShell): `$env:MODEL_NAME="qwen3.5:2b"` or
with Gemini Api key: `$env:GEMINI_API_KEY="paste-your-key-here"`

macOS or Linux: `export MODEL_NAME=qwen3.5:2b`

**7. Start the app.**
```bash
python app.py
```
![App screenshot](screenshot.png)

**8. Your browser opens automatically** (http://127.0.0.1:7860). Fill in the form and click **Plan my trip**.

To run the tests:
```bash
pip install pytest
python -m pytest
```

## Optional: much faster with the Gemini free tier
Create a free key in [Google AI Studio](https://aistudio.google.com/apikey), set it in the terminal, then start the app.

Windows (PowerShell): `$env:GEMINI_API_KEY="your-key"`

macOS or Linux: `export GEMINI_API_KEY="your-key"`

The model then runs on Google's servers, not your laptop. Free-tier rate limits apply and Google may use your prompts to improve its products. Never put the key in your code or on GitHub. Without a key, the web app uses Ollama.

## Troubleshooting
| Problem | Fix |
|---|---|
| "The agent failed" | Open Ollama and check the model with `ollama list` |
| Very slow | Use the smaller model and close other programs |
| Destination not found | Enter a city as `City, Country` |
| PowerShell blocks activation | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again |

## Limitations
- Local models can make mistakes, including in budget totals. Verify prices and opening hours.
- The weather forecast covers about the next 16 days.
- The budget does not include travel to the destination.
