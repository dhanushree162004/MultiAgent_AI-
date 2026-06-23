import json
from pathlib import Path
import random

# Configuration
OUTPUT_FILE = Path(__file__).parent / "evaluation_scenarios.json"

def generate_scenarios():
    scenarios = []
    
    # 1. Multi-step Reasoning (25)
    for i in range(1, 26):
        scenarios.append({
            "scenario_id": f"eval_ms_{i:03d}",
            "category": "multi_step_reasoning",
            "difficulty": "hard",
            "task": f"Analyze the cross-dependency between {random.choice(['AWS S3', 'Kubernetes', 'LLM context'])} and {random.choice(['ETL pipelines', 'cost monitoring'])} to determine if a 15% efficiency gain is feasible.",
            "expected_agent_path": ["planner", "retrieval", "research", "critic"],
            "ground_truth": {
                "answer": "Feasible only if the asynchronous overhead is minimized.",
                "reasoning_steps": ["Identify current efficiency", "Check async overhead", "Calculate net gain"]
            },
            "failure_modes": {"ambiguity": "low", "missing_info": False, "contradictory_info": False}
        })

    # 2. Ambiguous Requests (20)
    for i in range(1, 21):
        scenarios.append({
            "scenario_id": f"eval_amb_{i:03d}",
            "category": "ambiguous_request",
            "difficulty": "intermediate",
            "task": f"Optimize the system performance for the next quarter using the '{random.choice(['standard', 'legacy', 'v2'])}' method.",
            "expected_agent_path": ["planner", "supervisor"],
            "ground_truth": {
                "answer": "Clarification needed: Multiple versions of this method exist.",
                "reasoning_steps": ["Check method versions", "Identify ambiguity", "Request clarification"]
            },
            "failure_modes": {"ambiguity": "high", "missing_info": False, "contradictory_info": False}
        })

    # 3. Missing-Information Cases (20)
    for i in range(1, 21):
        scenarios.append({
            "scenario_id": f"eval_miss_{i:03d}",
            "category": "missing_information",
            "difficulty": "hard",
            "task": f"Calculate the annual budget projection based on the {random.choice(['2025 growth rate', 'Q4 server costs'])} which are not yet finalized.",
            "expected_agent_path": ["retrieval", "critic"],
            "ground_truth": {
                "answer": "Calculation stalled: Growth rate data for 2025 is missing from the knowledge base.",
                "reasoning_steps": ["Search for 2025 data", "Confirm data absence", "Report missing info"]
            },
            "failure_modes": {"ambiguity": "low", "missing_info": True, "contradictory_info": False}
        })

    # 4. Contradictory-Information Cases (20)
    for i in range(1, 21):
        scenarios.append({
            "scenario_id": f"eval_cont_{i:03d}",
            "category": "contradictory_information",
            "difficulty": "expert",
            "task": f"Verify the safety protocol for {random.choice(['nuclear storage', 'patient data'])} where doc A says 48h and doc B says 24h.",
            "expected_agent_path": ["research", "critic", "supervisor"],
            "ground_truth": {
                "answer": "Contradiction found: Document A (48h) and Document B (24h) conflict. Defaulting to most restrictive (24h) and flagging for human review.",
                "reasoning_steps": ["Retrieve doc A and B", "Identify conflict", "Apply safety-first heuristic"]
            },
            "failure_modes": {"ambiguity": "medium", "missing_info": False, "contradictory_info": True}
        })

    # 5. Tool Orchestration / Factual (25)
    for i in range(1, 26):
        scenarios.append({
            "scenario_id": f"eval_tool_{i:03d}",
            "category": "tool_orchestration",
            "difficulty": "medium",
            "task": f"Use the calculator to compute the TCO of a {random.randint(5, 50)}-server cluster over 3 years given a 5% inflation rate.",
            "expected_agent_path": ["execution", "calculator", "critic"],
            "ground_truth": {
                "answer": "TCO calculation should be ~$(dynamic_value).",
                "reasoning_steps": ["Extract server count", "Invoke calculator", "Validate output"]
            },
            "failure_modes": {"ambiguity": "low", "missing_info": False, "contradictory_info": False}
        })

    with open(OUTPUT_FILE, "w") as f:
        json.dump(scenarios, f, indent=4)

    print(f"Successfully generated {len(scenarios)} scenarios in {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_scenarios()
