# Autonomous AI Trip-Planning Agent

An autonomous agent that takes a high-level travel goal in plain English, plans the steps itself, calls live tools, recovers when something fails, and writes a structured Markdown report.

Example goal: `"Plan a 2-day trip to Mysuru under 8000 rupees, I like history and food"`

## What it does

1. **Accepts a goal** from the command line.
2. **Plans**: the LLM breaks the goal into steps (the plan is printed before any action).
3. **Acts**: on each turn the LLM chooses the next tool and its arguments, and the program runs it.
4. **Observes**: every result, or error, is stored in a history (together with the model's reasoning) that the LLM sees on the next turn.
5. **Self-corrects**: if a tool fails, the LLM reads the error and decides whether to retry, use another tool, or continue without that information.
6. **Reports**: the LLM writes a final Markdown report (summary, itinerary, budget, weather, what failed and how it was handled, limitations).

No answers, plans or recovery rules are hard-coded. The LLM makes every decision, and all data comes from live sources.

## Architecture

![Architecture diagram](architecture.png)

Control flow: `main.py` -> `planner.py` (plan) -> `agent.py` loop (decide -> call tool -> record result or error -> repeat) -> final report -> saved log in `logs/`.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point. Reads the goal, runs the agent, prints and saves the run to `logs/` |
| `agent.py` | The agent loop: decide, act, observe, recover, report |
| `planner.py` | Asks the LLM to turn the goal into steps |
| `llm.py` | Gemini API client (model `gemini-3.5-flash-lite`), with retry and waiting on temporary errors (503, 429) |
| `tools.py` | The tools: `weather`, `wiki`, `calculator` |
| `test_tools.py` | Unit tests for the tools |
| `logs/` | Sample run transcripts |
| `WRITEUP.md` | Design decisions, limitations, future work |

## Tools

| Tool | Source | Purpose |
|---|---|---|
| `weather(city)` | Open-Meteo (live, no key needed) | 3-day forecast: temperatures and rain probability |
| `wiki(place)` | Wikipedia REST API (live, no key needed) | Short summary of a place |
| `calculator(numbers, operation)` | Local | Add or multiply a list of numbers, used for budgets |

## Installation

Requirements: Python 3 (tested with Python 3.13.7) and a free Gemini API key from https://aistudio.google.com/apikey.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Then open `.env` and replace `paste_your_key_here` with your key:

```
GEMINI_API_KEY=your_key_here
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.

## Usage

```powershell
python main.py "Plan a 2-day trip to Mysuru under 8000 rupees, I like history and food"
```

The run prints the plan, each turn's reasoning, each tool call and result, and the final report. The same output is saved to `logs/run_<date>_<time>.txt`.

### Demonstrating the induced failure

The weather tool has a switch that simulates a timeout. **This failure is simulated on purpose** to show recovery:

```powershell
$env:SIMULATE_WEATHER_TIMEOUT="1"
python main.py "Plan a 3-day trip to Udupi under 8000 rupees, I like beaches and temples"
Remove-Item Env:SIMULATE_WEATHER_TIMEOUT
```

macOS / Linux: `SIMULATE_WEATHER_TIMEOUT=1 python main.py "..."`

## Failure handling

| Failure | How it is handled |
|---|---|
| Tool error or timeout (including the simulated weather timeout) | The error is caught, stored in the history, and shown to the LLM, which decides the next action |
| Wikipedia page not found | A clear error is raised, and the LLM tries a different place |
| Unknown city or bad tool arguments | Same: the error goes into the history |
| LLM returns valid JSON that is not an object | The error is recorded and the LLM is asked again on the next turn |
| LLM returns invalid JSON | **Not recovered**: the run stops and the error is written to the log |
| Gemini busy (503) or rate limited (429) | `llm.py` makes up to 4 attempts (3 retries), waiting 2, 4 and 8 seconds between them |
| Runaway loop | The loop stops after `max_steps` (10) |
| Crash in a run | The error is written to the log |

## Sample runs

| Log | Shows |
|---|---|
| `logs/run_20261202_141023.txt` | A normal run in which all four tool calls succeed, including a real Gemini "busy" response retried automatically |
| `logs/run_20261202_130117.txt` | The induced weather timeout: the agent continues without weather, and the report states that weather was unavailable |
| `logs/run_20261202_123333.txt` | The induced weather timeout plus a real Wikipedia "not found" for "Udupi Sri Krishna Temple", recovered by searching "Udupi" (recorded with an earlier version of the report prompt) |

## Tests

```powershell
python -m unittest -v
```

The tests cover the calculator and the simulated weather timeout, and run offline.

## Assumptions and limitations

- No dataset is used. All data is fetched live, as the assignment requires.
- **Prices are estimates.** No tool provides real hotel, transport or ticket prices, so the LLM estimates them and the report labels them as estimates. The budget figures are passed to the calculator without labels, so the breakdown in the report is the LLM's interpretation.
- The weather failure is **simulated**, as described above.
- Wikipedia may not have pages for very specific places, so some lookups fail.
- The LLM sometimes adds place details from its own general knowledge that did not come from a tool result.
- Output quality depends on the LLM and varies between runs.
- Invalid JSON from the LLM is not recovered: the run stops and the error is logged.
- Network errors and timeouts when calling Gemini are not retried; only 503 and 429 responses are.
- Free-tier Gemini models can be busy; the retry logic reduces but doesn't remove this.

## AI assistance

I used an AI assistant (Claude) while building this project: it explained concepts, suggested the structure, provided example code for parts of the project, and helped debug errors. I typed, ran, tested and adapted the code, and I wrote the prompts and chose the design. I did not copy code from public repositories.
