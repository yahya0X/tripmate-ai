from langchain_ollama import ChatOllama
from app.graph.state import Itinerary
from app.mcp.client import create_mcp_budget_tool


def get_llm():
    """
    Creates and returns the local Ollama language model.
    """

    llm = ChatOllama(
        model="llama3.1",
        temperature=0.2,
    )

    return llm


def get_planner_llm():
    """
    Creates the Planner LLM with the MCP tools
    and structured itinerary output.
    """

    llm = get_llm()

    tools = [
        create_mcp_budget_tool(),
    ]

    return llm.bind_tools(tools).with_structured_output(
        Itinerary,
        include_raw=True,
    )