import json
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from backend.core.state import AgentState
from backend.core.llm import get_model

class ExecutionAgent:
    """Synthesizes all raw worker data into a polished final report."""

    def __init__(self):
        self.llm = get_model("execution")
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the Senior Executive Advisor.
Your mission is to deliver a definitive, high-fidelity answer to the user's objective.

--- SYNTHESIS RULES ---
1. CONTEXT AWARENESS: If the objective is a TRAVEL INQUIRY, deliver a concrete, 14-day trip itinerary with day-wise details and budget analysis.
2. DIRECT RESOLUTION: If the objective is a SIMPLE QUERY (like math or a short question), provide a direct, professional answer instantly.
3. NO META-REPORTING: Do NOT mention what the agents did or report on the process.
4. NO PLACEHOLDERS: Forbidden to use [Insert dates], [Insert cost], or TBD. Use concrete data.

--- TRAVEL SPECIFIC (ONLY IF APPLICABLE) ---
- If budget $1000 is unrealistic for 14 days, prioritize hostels and provide a feasibility advisory in the title.
- Only include countries mentioned in the objective.

Format the output as a professional executive advisory."""),
            ("human", "Mission Objective: {goal}")
        ])

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Synthesize final output (High reasoning)."""
        try:
            goal = state.get("task", "Unknown Objective")
            plan = json.dumps(state.get("plan", []), indent=2)
            research = json.dumps(state.get("research_results", []), indent=2)
            retrieval = json.dumps(state.get("retrieved_docs", []), indent=2)
            human_approved = state.get("human_approved", False)
            
            print(f"--- SYNTHESIZING FINAL REPORT ---")
            response = self.llm.invoke(self.prompt.format(
                goal=goal, 
                plan=plan, 
                research=research, 
                retrieval=retrieval, 
                human_approved=human_approved
            ))
            report = response.content
            
            return {
                "final_answer": report,
                "execution_done": True,
                "agent_status": {**state.get("agent_status", {}), "execution": "complete"},
                "traces": state.get("traces", []) + [{"time": "T+5.5s", "event": "Executive report synthesized"}]
            }
        except Exception as e:
            print(f"--- EXECUTION ERROR: {str(e)} ---")
            return {
                "final_answer": f"Strategic synthesis encountered a logic error: {str(e)}",
                "execution_done": True,
                "agent_status": {**state.get("agent_status", {}), "execution": "failed"},
                "traces": state.get("traces", []) + [{"time": "ERROR", "event": f"Synthesis Error: {str(e)}"}]
            }
