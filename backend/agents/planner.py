import json
import re
from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate
from backend.core.state import AgentState
from backend.core.llm import get_model

class PlannerAgent:
    """Decomposes complex requests into actionable sub-tasks."""

    def __init__(self):
        self.llm = get_model("planner")
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a Strategic Planning Agent. 
Decompose the user request into between 3 and 6 high-level reasoning steps.

RULES:
- DO NOT generate booking actions or implementation details.
- DO NOT assume specific purchases.
- Focus on: Understanding constraints, Gathering information, Generating solutions, and Validation.

OUTPUT FORMAT:
Provide ONLY a JSON array of strings.
Example: ["Identify travel constraints", "Research destinations", "Estimate costs", "Generate itinerary"]"""),
            ("human", "Request: {input}")
        ])

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Generate or update the execution plan."""
        user_request = state["messages"][0][1]
        print(f"--- STRATEGIC PLANNING FOR: {user_request} ---")
        
        response = self.llm.invoke(self.prompt.format(input=user_request))
        content = response.content
        
        try:
            # Robust Regex Parsing for JSON
            match = re.search(r'\[.*\]', content, re.DOTALL)
            if match:
                steps = json.loads(match.group())
            else:
                steps = json.loads(content)
        except Exception as e:
            print(f"Parsing failed: {e}. Fallback triggered.")
            steps = []

        # Logic Safeguard: Never return an empty plan
        if not steps or not isinstance(steps, list) or len(steps) == 0:
            print("--- WARNING: PLANNER RETURNED BLANK. FORCING SYNTHETIC FALLBACK ---")
            steps = ["Synthesize direct answer for objective"]
        print(f"--- PLAN GENERATED: {len(steps)} steps ---")
        traces = state.get("traces", [])
        traces.append({"time": "T+2.1s", "event": f"Strategic plan created with {len(steps)} phases"})
        
        return {
            "plan": steps,
            "remaining_tasks": steps,
            "traces": traces,
            "total_tokens": state.get("total_tokens", 0) + 150
        }
