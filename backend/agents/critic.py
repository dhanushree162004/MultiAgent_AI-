import json
import re
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from backend.core.state import AgentState
from backend.core.llm import get_model

class CriticAgent:
    """Evaluates output quality, checks for hallucinations, and validates plan completion."""

    def __init__(self):
        self.llm = get_model("critic")
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the Quality Assurance and Critic Agent.
Evaluate the current progress of the task against the original user goal and the generated plan.

CRITERIA:
1. Factuality: Are the claims supported by retrieved evidence?
2. Completeness: Are all steps in the plan finished?
3. Accuracy: Are calculations correct?
4. Hallucination: Is there any invented data?

Respond with a score (0.0 to 1.0) and a brief feedback string.
If score < 0.8, recommend a correction step."""),
            ("human", "Goal: {goal}\nPlan: {plan}\nEvidence: {evidence}\nLatest Result: {result}")
        ])

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Critique the findings for logical and financial feasibility."""
        print("--- CRITIC EVALUATING OUTPUTS ---")
        
        goal = state["messages"][0][1]
        plan = state.get("plan", [])
        evidence = state.get("execution_output", "No execution output found.")
        
        # 1. LLM Evaluation (Structural & Qualitative)
        response = self.llm.invoke(self.prompt.format(
            goal=goal, plan=plan, evidence=evidence, result=evidence
        ))
        
        # 2. PROGRAMMATIC SKEPTICISM (Mathematical Constraints)
        goal_text = goal.lower()
        score = 0.9 # Default
        feedback = "Plan grounded."
        
        # Budget Check Logic
        budget_match = re.search(r'\$(\d+)', goal_text)
        user_budget = int(budget_match.group(1)) if budget_match else 5000
        
        # Heuristic: Find all dollar amounts in evidence and sum them
        costs = [int(n) for n in re.findall(r'\$(\d+)', evidence)]
        est_total = sum(costs) if costs else 0
        
        # Sanity Floors for International Travel (MSc Requirements)
        days_match = re.search(r'(\d+)-day', goal_text)
        days = int(days_match.group(1)) if days_match else 4
        
        # programmatically reject impossible budgets
        is_high_risk_dest = any(city in goal_text for city in ["japan", "tokyo", "singapore", "paris"])
        has_approval = state.get("human_approved", False)

        if is_high_risk_dest:
            min_floor = days * 150 # $150/day floor
            if user_budget < min_floor or (est_total > user_budget):
                if has_approval:
                    # User said go, but constraints are still broken
                    score = 0.45 
                    feedback = f"AUTHORIZED CONSTRAINT VIOLATION: Projecting ${est_total} total. Requested limit ${user_budget} is unrealistic. Best-effort synthesis active."
                else:
                    score = 0.4
                    feedback = f"BUDGET RISK: Est. Total (${est_total}) exceeds user limit (${user_budget}). Impossible mission detected."
                
                print(f"--- CRITIC LOGIC: {feedback} ---")

        # 3. Handle LLM output if not hard-rejected
        if score > 0.5:
            try:
                match = re.search(r'\{.*\}', response.content, re.DOTALL)
                critique = json.loads(match.group()) if match else json.loads(response.content)
                score = float(critique.get("score", score))
                feedback = critique.get("feedback", feedback)
            except:
                pass

        return {
            "confidence_score": score,
            "critic_feedback": {"score": score, "feedback": feedback},
            "critic_done": True,
            "traces": state.get("traces", []) + [
                {"time": "VALID", "event": feedback},
                {"time": "SCORE", "event": f"Validation Intensity: {score*100}%"}
            ]
        }
