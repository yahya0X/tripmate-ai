from pathlib import Path
import sys

from mcp.server.mcpserver import MCPServer


# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.loader import load_documents
from app.rag.chunker import split_into_chunks


mcp = MCPServer("TripMate Tools")


@mcp.tool()
def get_destination_info(destination: str) -> str:
    """
    Returns travel knowledge for a destination.
    """

    if destination.lower() != "rome":
        return f"No local travel knowledge is available for {destination}."

    return load_documents()

@mcp.tool()
def calculate_daily_budget(
    total_budget: float,
    number_of_days: int,
) -> str:
    """
    Calculates the available daily travel budget.
    """

    if number_of_days <= 0:
        return "Number of days must be greater than zero."

    daily_budget = total_budget / number_of_days

    return (
        f"Total budget: €{total_budget:.2f}\n"
        f"Number of days: {number_of_days}\n"
        f"Daily budget: €{daily_budget:.2f}"
    )
@mcp.tool()
def search_attractions(keyword: str) -> str:
    """
    Searches the local Rome travel knowledge
    for attractions matching a keyword.
    """

    text = load_documents()
    chunks = split_into_chunks(text)

    matches = []

    for chunk in chunks:
        if keyword.lower() in chunk.lower():
            matches.append(chunk)

    if not matches:
        return f"No attractions found for '{keyword}'."

    return "\n\n".join(matches)
if __name__ == "__main__":
    mcp.run()
