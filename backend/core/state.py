from typing import Annotated, List, Dict, Any, TypedDict, Union, Sequence
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    """The unified intelligence state for the AEGIS multi-agent cluster."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_id: str
    task: str
    plan: List[str]
    remaining_tasks: List[str]
    current_step_index: int
    research_results: List[Dict[str, Any]]
    retrieved_docs: List[Dict[str, Any]]
    execution_output: str
    final_answer: str
    
    # Logic Gate Flags
    research_done: bool
    retrieval_done: bool
    execution_done: bool
    critic_done: bool
    is_complete: bool
    need_human_approval: bool
    human_approved: bool
    confidence_score: float
    
    # Observability & Metrics
    total_tokens: int
    estimated_cost: float
    latency_ms: float
    traces: List[Dict[str, Any]]
    agent_status: Dict[str, str]
    tool_calls: List[Dict[str, Any]]
    session_id: str
    error_log: List[str]
