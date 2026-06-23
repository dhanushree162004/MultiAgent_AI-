import json
from pathlib import Path

KB_FILE = Path(__file__).parent / "knowledge_base.jsonl"
EVAL_FILE = Path(__file__).parent / "evaluation_scenarios.json"

def validate():
    print("--- Dataset Validation Report ---")
    
    # Knowledge Base
    if not KB_FILE.exists():
        print(f"FAILED: {KB_FILE} not found")
    else:
        with open(KB_FILE, "r") as f:
            kb_lines = f.readlines()
        print(f"KB Chunks: {len(kb_lines)}")
        if len(kb_lines) >= 1000:
            print("  [SUCCESS] Count >= 1,000")
        else:
            print(f"  [FAILURE] Count {len(kb_lines)} < 1,000")

    # Eval Scenarios
    if not EVAL_FILE.exists():
        print(f"FAILED: {EVAL_FILE} not found")
    else:
        with open(EVAL_FILE, "r") as f:
            evals = json.load(f)
        print(f"Eval Scenarios: {len(evals)}")
        if len(evals) >= 100:
            print("  [SUCCESS] Count >= 100")
        else:
            print(f"  [FAILURE] Count {len(evals)} < 100")

        # Check categories
        categories = {}
        for e in evals:
            cat = e.get("category")
            categories[cat] = categories.get(cat, 0) + 1
        
        print("\nScenario Distribution:")
        for cat, count in categories.items():
            print(f"  - {cat}: {count}")

        # Basic Schema Check
        required_keys = ["scenario_id", "category", "task", "ground_truth", "failure_modes"]
        missing_keys_count = 0
        for e in evals:
            for k in required_keys:
                if k not in e:
                    missing_keys_count += 1
        if missing_keys_count == 0:
            print("\n  [SUCCESS] All scenarios match schema requirements.")
        else:
            print(f"\n  [FAILURE] {missing_keys_count} instances of missing keys in scenarios.")

if __name__ == "__main__":
    validate()
