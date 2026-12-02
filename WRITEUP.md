# Write-up: Autonomous Trip-Planning Agent

## Goal and approach

I chose travel planning, one of the example goals in the assignment. The agent takes a goal such as "Plan a 2-day trip to Mysuru under 8000 rupees, I like history and food", plans steps, uses live tools, recovers from failures and writes a Markdown report. I kept the system small so each part is easy to explain and test.

## Design decisions

- **The LLM decides, the code acts.** The model chooses the plan, which tool to call and when to finish. My Python code only runs the chosen tool and records what happened. Nothing about the answer is hard-coded.
- **Plan first, then act.** `planner.py` prints a plan before any tool runs, which gives a visible planning trace. The loop then decides one action at a time using everything that has happened so far, so it can depart from the plan when results demand it.
- **Errors are information, not crashes.** Every tool call is wrapped in `try / except`. The error text is stored in the history and shown to the model on the next turn, so recovery is the model's decision. The logs show it switching to other places after a Wikipedia miss and continuing without weather after a timeout.
- **Live data only.** Weather (Open-Meteo) and place facts (Wikipedia) are fetched at run time, as the assignment requires. Both need no API key, which makes setup easier.
- **Retries where they belong.** Temporary Gemini errors (503, 429) are retried with growing waits inside `llm.py`, which keeps that concern separate from the agent logic. During testing a real 503 was retried automatically.
- **Safety and structure.** The loop stops after 10 turns, every web request has a timeout, each run is logged to `logs/`, and the code is split into one file per concern with unit tests for the tools.

## Limitations

- **Costs are estimates.** No tool provides real prices, so the LLM estimates them. The calculator receives bare numbers without labels, so the report's budget breakdown is partly the model's interpretation.
- **The agent doesn't verify its own output.** It could, for example, check that the itinerary respects the weather or the budget.
- **Wikipedia coverage is uneven,** so lookups for specific places can fail and the itinerary becomes less specific.
- **Results vary between runs,** because the output depends on the LLM.
- **Test coverage is small.** The tools are tested offline, but the planner and agent loop are not.
- **Retry policy is left to the model.** After the simulated weather timeout the agent moved on instead of retrying once.

## What I would do with more time

1. Make the calculator take labelled items (for example `{"hotel": 1500, "food": 800}`) so the budget breakdown is traceable.
2. Add a price-lookup tool and a places-search tool to replace guessed costs and thin Wikipedia coverage.
3. Add a self-check step in which the agent verifies the budget total and the rain-aware schedule before reporting.
4. Test the planner and agent loop with a fake LLM, and measure how consistent the agent is across several runs of the same goal.
5. Add a clear retry policy per tool (for example, retry once on timeout) and per-turn timing in the logs.
6. Let the agent ask the user a question when the goal is ambiguous.
