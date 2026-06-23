import json
import re
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END
from backend.core.state import AgentState
from backend.core.llm import get_model

class SupervisorAgent:
    """The central decision maker coordinating agent workflows."""

    def __init__(self):
        self.llm = get_model("supervisor")
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the Supervisor of an Autonomous Multi-Agent AI Platform.
Your goal is to coordinate specialized agents to solve complex tasks.

AVAILABLE AGENTS:
- Planner: Creates and updates the execution plan.
- Research: Conducts web searches for external data.
- Retrieval: Fetches internal technical documents.
- Execution: Runs tools like calculators, DB queries, and APIs.
- Critic: Validates the quality of findings and final answers.
- Memory: Manages long-term storage of results.

DECISION LOGIC:
1. If the task is new, route to 'planner'.
2. If the planner has a plan, route to 'research' or 'retrieval' based on the first step.
3. If enough evidence exists but requires calculation/action, route to 'execution'.
4. If a result is ready, route to 'critic' for validation.
5. If the critic rejects, route back to the appropriate agent for correction.
6. If the task is finished and validated, route to 'memory' then 'END'.
7. If costs exceed $1.00 or ambiguous input is detected, route to 'human'.

CURRENT STATE:
{state_summary}

Respond with a JSON object containing 'next_agent' and 'reasoning'."""),
            ("human", "{input}")
        ])

    def route(self, state: AgentState) -> Dict[str, Any]:
        """State Machine: Ensures linear progression through Workers, Synthesis, and Validation."""
        messages = state.get("messages", [])
        task = messages[0][1] if messages else "Unknown"
        plan = state.get("plan", [])
        remaining = state.get("remaining_tasks", [])
        traces = state.get("traces", [])
        
        # DYNAMIC STATUS MAPPING
        status = {
            "supervisor": "complete" if state.get("is_complete") else "working",
            "planner": "complete" if plan else "idle",
            "research": "complete" if state.get("research_done") else "idle",
            "retrieval": "complete" if state.get("retrieval_done") else "idle",
            "execution": "complete" if state.get("execution_done") else "idle",
            "critic": "complete" if state.get("critic_done") else "idle",
            "memory": "complete" if state.get("memory_summary") else "idle"
        }

        # 0. Intent-Based Routing (Low Latency Bypass)
        is_math = bool(re.match(r'^[\d\s\+\-\*\/\(\)\.=]+$', task))
        is_short = len(task.split()) <= 5
        
        if is_math or is_short:
            print(f"--- SUPERVISOR: SIMPLE TASK DETECTED -> BYPASSING PLANNER ---")
            if not state.get("execution_done"):
                status["execution"] = "working"
                return {"next_agent": "execution", "agent_status": status}

        # 1. Strategic Planning
        if not plan:
            print(f"--- SUPERVISOR ROUTING TO: planner ---")
            status["planner"] = "working"
            traces.append({"time": "INIT", "event": "Planner started"})
            return {"next_agent": "planner", "traces": traces, "agent_status": status}

        # 2. Coordinate Information Workers (Research + Retrieval)
        if remaining and len(remaining) > 0:
            next_task = remaining[0].lower()
            if any(k in next_task for k in ["research", "find", "search", "web", "price", "flight", "hotel", "visit"]): 
                print(f"--- SUPERVISOR ROUTING TO: research ---")
                status["research"] = "working"
                return {"next_agent": "research", "agent_status": status}
            elif any(k in next_task for k in ["retrieve", "memory", "pref", "document", "history"]): 
                print(f"--- SUPERVISOR ROUTING TO: retrieval ---")
                status["retrieval"] = "working"
                return {"next_agent": "retrieval", "agent_status": status}
            else:
                print(f"--- SUPERVISOR ROUTING TO: research (default) ---")
                status["research"] = "working"
                return {"next_agent": "research", "agent_status": status}

        # 3. Executive Synthesis (Execution)
        if not state.get("execution_done"):
            print(f"--- SUPERVISOR ROUTING TO: execution ---")
            status["execution"] = "working"
            traces.append({"time": "SYNTH", "event": "Final synthesis started"})
            return {"next_agent": "execution", "agent_status": status}

        # 4. Critic Validation
        if not state.get("critic_done"):
            print(f"--- SUPERVISOR ROUTING TO: critic ---")
            status["critic"] = "working"
            traces.append({"time": "VALID", "event": "Critic evaluating findings"})
            return {"next_agent": "critic", "agent_status": status}

        # 5. HUMAN-IN-THE-LOOP Audit
        is_approved = state.get("human_approved", False)
        if state.get("critic_done") and state.get("confidence_score", 1.0) < 0.6 and not is_approved:
            print(f"--- SUPERVISOR ROUTING TO: human (approval needed) ---")
            status["supervisor"] = "waiting"
            traces.append({"time": "WAIT", "event": "Mission identified budget risks. Waiting for human audit approval."})
            return {"next_agent": END, "agent_status": status, "need_human_approval": True}

        # 6. Memory Archival
        if not state.get("memory_summary"):
            print(f"--- SUPERVISOR ROUTING TO: memory ---")
            status["memory"] = "working"
            return {"next_agent": "memory", "agent_status": status}

        # 7. Platform Completion
        print(f"--- PLATFORM MISSION COMPLETE: {state.get('session_id')} ---")
        status["memory"] = "complete"
        traces.append({"time": "END", "event": "Platform mission successful"})
        
        return {
            "is_complete": True, 
            "next_agent": END, 
            "traces": traces,
            "agent_status": status
        }
