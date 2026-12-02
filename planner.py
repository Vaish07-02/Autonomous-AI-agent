"""Turns a goal into steps."""
import json
from llm import ask_llm

def make_plan(goal, tool_descriptions):
    """Return a list of steps chosen by the model."""
    
    
    prompt = f"""You are the planner of a travel agent.
Goal: {goal}
Available tools:
{tool_descriptions}

Break the goal into short steps, considering the budget and interests.
Reply with only JSON in exactly this shape:
{{"steps": [{{"task": "what to do", "tool": "tool name or none", "reason": "why"}}]}}"""

    plan = json.loads(ask_llm(prompt, json_mode=True))
    print("RAW PLAN:", plan)
    if not isinstance(plan, dict) or not plan.get("steps"):
        raise ValueError("Planner returned no steps")
    return plan["steps"]