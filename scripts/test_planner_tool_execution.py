import asyncio

from app.llm.ollama import get_planner_llm
from app.mcp.client import call_mcp_tool


def main():
    llm = get_planner_llm()

    response = llm.invoke(
        """
You are planning a trip to Rome.

The traveler has:
- 3 days
- €600 total budget

Use the calculate_daily_budget tool to determine
the available daily budget.
"""
    )

    print("Planner response:")
    print(response)

    if not response.tool_calls:
        print("\nThe Planner did not request a tool.")
        return

    tool_call = response.tool_calls[0]

    print("\nRequested tool:")
    print(tool_call["name"])

    print("\nArguments:")
    print(tool_call["args"])

    result = asyncio.run(
        call_mcp_tool(
            tool_call["name"],
            tool_call["args"],
        )
    )

    print("\nMCP result:")
    print(result)


if __name__ == "__main__":
    main()