import math
import operator
import json
import random
import time
from typing import Annotated, List, Dict, Any, Optional
from langchain_core.tools import tool
from duckduckgo_search import DDGS
from pathlib import Path

class ToolHub:
    """Centralized Tool Hub for the Multi-Agent Platform."""

    @staticmethod
    @tool
    def web_search(query: str) -> str:
        """Search the web for real-time information and current events. Useful for Research Agent."""
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=5))
                if not results:
                    return "No results found."
                return "\n\n".join([f"Title: {r['title']}\nContent: {r['body']}" for r in results])
        except Exception as e:
            return f"Search Error: {str(e)}"

    @staticmethod
    @tool
    def document_retrieval(query: str) -> str:
        """Retrieve relevant technical documentation from the internal knowledge base. Useful for Retrieval Agent."""
        # Simple local search mock for now, will link to Vector DB later
        kb_path = Path(__file__).parents[2] / "dataset" / "knowledge_base.jsonl"
        if not kb_path.exists():
            return "Knowledge base not found."
        
        matches = []
        with open(kb_path, "r") as f:
            for line in f:
                doc = json.loads(line)
                # Naive keyword matching for demonstration
                if any(word.lower() in doc["content"].lower() for word in query.split()):
                    matches.append(doc["content"])
                if len(matches) >= 3:
                    break
        
        if not matches:
            return "No relevant internal documents found."
        return "\n---\n".join(matches)

    @staticmethod
    @tool
    def calculator(expression: str) -> str:
        """Evaluate mathematical expressions. Useful for Execution Agent. Example: '45 * (12 + 7)'"""
        try:
            # Using a safe evaluation subset
            allowed_names = {"sqrt": math.sqrt, "pow": pow, "log": math.log}
            result = eval(expression, {"__builtins__": {}}, allowed_names)
            return f"Result: {result}"
        except Exception as e:
            return f"Calculation Error: {str(e)}"

    @staticmethod
    @tool
    def database_query(query: str) -> str:
        """Query the internal database for structured records (e.g., users, costs, status)."""
        # Mock database interface
        mock_data = {
            "SELECT COUNT(*) FROM users": "15,402",
            "SELECT SUM(cost) FROM operations": "$1,240.25",
            "SELECT status FROM system": "All systems operational"
        }
        return mock_data.get(query.strip(), "Error: Query returned 0 rows or Invalid SQL.")

    @staticmethod
    @tool
    def external_api(endpoint: str, params: Optional[Dict] = None) -> str:
        """Call external services for specialized data (e.g., finance, weather, location)."""
        # Mock API gateway
        endpoints = {
            "weather": lambda p: f"Current weather in {p.get('city', 'Unknown')}: 22°C, Sunny.",
            "finance": lambda p: f"Stock price for {p.get('ticker', 'UNKNOWN')}: ${random.uniform(100, 500):.2f}",
            "status": lambda p: "Service UP (200 OK)"
        }
        handler = endpoints.get(endpoint.lower())
        if handler:
            return handler(params or {})
        return f"Error: 404 Endpoint '{endpoint}' not found."

def get_all_tools():
    hub = ToolHub()
    return [
        hub.web_search,
        hub.document_retrieval,
        hub.calculator,
        hub.database_query,
        hub.external_api
    ]
