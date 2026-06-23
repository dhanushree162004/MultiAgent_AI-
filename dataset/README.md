# Autonomous Multi-Agent AI Operations Platform - Dataset

This directory contains the foundational dataset for testing and evaluating the Autonomous Multi-Agent AI Operations Platform.

## Contents

- `knowledge_base.jsonl`: 1,020 knowledge chunks covering 12 domains.
- `evaluation_scenarios.json`: 110 structured evaluation scenarios for agent testing.
- `generate_knowledge_base.py`: Script to regenerate the knowledge base.
- `generate_eval_scenarios.py`: Script to regenerate evaluation scenarios.
- `validate_dataset.py`: Utility to verify dataset integrity.

## Dataset Specifications

### Knowledge Base (1,020 chunks)
- **Domains**: AI/ML, Cloud, Data Engineering, DevOps, Cybersecurity, etc. (12 total)
- **Format**: JSONL (one JSON object per line)
- **Schema**: `id`, `domain`, `sub_domain`, `title`, `content`, `difficulty`, `tags`, `metadata`.

### Evaluation Suite (110 scenarios)
- **Multi-step Reasoning (25)**: Tasks requiring complex planning and sequential tool use.
- **Ambiguous Requests (20)**: Inputs with intentional vagueness to test supervisor clarification logic.
- **Missing-Information (20)**: Scenarios where the KB lacks key facts, testing failure detection and research agents.
- **Contradictory-Information (20)**: Conflicting technical facts to test critic and resolution logic.
- **Tool Orchestration (25)**: Standard calculator and factual retrieval tasks.

## Validation Stats
- **Total Chunks**: 1,020
- **Total Scenarios**: 110
- **Schema Compliance**: 100%
