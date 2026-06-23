import json
import time
from pathlib import Path
from backend.core.graph import create_platform_graph

def run_evaluations():
    """Run the 110 eval scenarios through the agent platform."""
    eval_path = Path(__file__).parents[2] / "dataset" / "evaluation_scenarios.json"
    if not eval_path.exists():
        print("Evaluation scenarios file not found.")
        return

    with open(eval_path, "r") as f:
        scenarios = json.load(f)

    graph = create_platform_graph()
    results = []

    print(f"Starting Evaluation for {len(scenarios)} scenarios...\n")
    
    for scenario in scenarios:
        start_time = time.time()
        
        # Initial state for the scenario
        initial_state = {
            "messages": [("human", scenario["task"])],
            "cost": 0.0,
            "next_agent": "planner",
            "is_complete": False
        }

        # Run through LangGraph
        final_state = graph.invoke(initial_state)
        
        latency = time.time() - start_time
        
        # Grading (Mock logic for now, will link to Critic outputs)
        report = {
            "scenario_id": scenario["scenario_id"],
            "category": scenario["category"],
            "success": not final_state.get("need_human_approval"),
            "latency_sec": round(latency, 2),
            "cost_usd": final_state.get("cost", 0.0),
            "hallucination_score": final_state.get("hallucination_score", 0.0)
        }
        results.append(report)
        print(f"Done: {scenario['scenario_id']} | Latency: {report['latency_sec']}s")

    # Save evaluation report
    report_path = Path(__file__).parent / "evaluation_report.json"
    with open(report_path, "w") as f:
        json.dump(results, f, indent=4)
    
    print(f"\nEvaluation Complete. Report saved to {report_path}")

if __name__ == "__main__":
    run_evaluations()
