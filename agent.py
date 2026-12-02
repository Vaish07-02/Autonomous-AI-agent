"""The loop: act, observe, decide."""
import json
from llm import ask_llm
from planner import make_plan
import tools

TOOL_DESCRIPTIONS = """- weather(city): 3-day forecast for a city
- wiki(place): short Wikipedia summary of a place
- calculator(numbers, operation): numbers is a list, operation is "add" or "multiply"
"""

TOOLS = {
    "weather": tools.weather,
    "wiki": tools.wiki,
    "calculator": tools.calculator,
}


def decide_next(goal, steps, history):
    """Ask the model for the next action."""
    steps_text = json.dumps(steps, default=str)
    history_text = json.dumps(history, default=str)
   
    prompt = f"""You are the decision-maker of a travel agent.
Goal: {goal}
Plan: {steps_text}
Tools:
{TOOL_DESCRIPTIONS}
Results and errors so far: {history_text}

Choose the next action: call one tool, or finish when you have enough information.
If a tool failed, read the error, then retry once with changed arguments, use another tool, or finish and say what is missing.
Never invent weather, facts or exact prices.
Reply with only a JSON object in exactly this shape:
{{"thought": "short reasoning", "action": "call_tool or finish", "tool": "tool name", "args": {{"city": "Mysuru"}}}}"""
    return json.loads(ask_llm(prompt, json_mode=True))


def run_agent(goal, max_steps=10):
    """Work towards the goal and return a final report."""
    steps = make_plan(goal, TOOL_DESCRIPTIONS)
    print("PLAN")
    for number, step in enumerate(steps, start=1):
        print(f"{number}. {step.get('task')} [tool: {step.get('tool')}] - {step.get('reason')}")

    history = []
    for turn in range(1, max_steps + 1):
        decision = decide_next(goal, steps, history)
        if not isinstance(decision, dict):
            history.append({"error": "decision was not a JSON object, reply with the required shape"})
            print("FAILED: decision was not a JSON object")
            continue
        print(f"\nTURN {turn}: {decision.get('thought')}")
        if decision.get("action") == "finish":
            break

        name = decision.get("tool")
        args = decision.get("args", {})
        print(f"CALL {name}({args})")
        try:
            result = TOOLS[name](**args)
            history.append({"tool": name, "args": args, "result": result})
            print("RESULT OK")
        except Exception as error:
            message = f"{type(error).__name__}: {error}"
            history.append({"tool": name, "args": args, "error": message})
            print(f"FAILED: {message}")
        history[-1]["thought"] = decision.get("thought")
    history_text = json.dumps(history, default=str)
   
    report_prompt = f"""You are the report writer of a travel agent.
Goal: {goal}
Everything the agent did, with tool results and errors: {history_text}

Write a final report in Markdown with these sections:
## Summary
## Day-by-day itinerary
## Budget (clearly marked as estimates)
## Weather notes
## What failed and how it was handled
## Limitations

Use only the tool results for facts and weather. Where prices are not from a tool, say they are rough estimates. If a tool failed and was not recovered, say what information is missing.
Give a specific plan for every day. If the forecast shows a high chance of rain, suggest indoor alternatives for that day.
Formatting: use # headings and plain "-" for bullets. Do not use asterisks (*) anywhere, so no bold or italic text."""
    return ask_llm(report_prompt)