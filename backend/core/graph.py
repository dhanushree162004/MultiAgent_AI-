from typing import Literal
from langgraph.graph import StateGraph, END
from backend.core.state import AgentState
from backend.agents.supervisor import SupervisorAgent
from backend.agents.planner import PlannerAgent
from backend.agents.critic import CriticAgent
from backend.agents.execution import ExecutionAgent
from backend.agents.info_agents import ResearchAgent, RetrievalAgent
from backend.agents.memory import MemoryAgent

def create_platform_graph():
    """Construct the LangGraph orchestration flow."""
    workflow = StateGraph(AgentState)

    # 1. Initialize Agents
    supervisor = SupervisorAgent()
    planner = PlannerAgent()
    critic = CriticAgent()
    execution = ExecutionAgent()
    research = ResearchAgent()
    retrieval = RetrievalAgent()
    memory_agent = MemoryAgent()

    # 2. Add Nodes
    workflow.add_node("supervisor", supervisor.route)
    workflow.add_node("planner", planner.execute)
    workflow.add_node("critic", critic.execute)
    workflow.add_node("execution", execution.execute)
    workflow.add_node("research", research.execute)
    workflow.add_node("retrieval", retrieval.execute)
    workflow.add_node("memory", memory_agent.execute)

    # 3. Define Edges & Routing logic
    workflow.set_entry_point("supervisor")

    def router(state) -> Literal["planner", "research", "retrieval", "execution", "critic", "memory", "__end__"]:
        next_agent = state.get("next_agent", "planner")
        if state.get("is_complete") or next_agent == "human":
            return "__end__"
        return next_agent

    workflow.add_conditional_edges(
        "supervisor",
        router,
        {
            "planner": "planner",
            "research": "research",
            "retrieval": "retrieval",
            "execution": "execution",
            "critic": "critic",
            "memory": "memory",
            "human": END,
            "__end__": END
        }
    )

    # Transition back to supervisor after each agent's work
    workflow.add_edge("planner", "supervisor")
    workflow.add_edge("research", "supervisor")
    workflow.add_edge("retrieval", "supervisor")
    workflow.add_edge("execution", "supervisor")
    workflow.add_edge("critic", "supervisor")
    workflow.add_edge("memory", "supervisor")

    return workflow.compile()

if __name__ == "__main__":
    app = create_platform_graph()
    print("Multi-Agent Platform Graph Compiled Successfully.")
