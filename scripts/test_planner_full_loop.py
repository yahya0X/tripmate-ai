import asyncio

from langchain_core.messages import HumanMessage, ToolMessage

from app.llm.ollama import get_planner_llm
from app.mcp.client import call_mcp_tool


def main():
    llm = get_planner_llm()

    messages = [
        HumanMessage(
            content="""
Plan a 3-day trip to Rome.

The traveler has a total budget of €600
and is interested in history and food.

Use the calculate_daily_budget tool when needed.
After receiving the tool result, create a concise
day-by-day itinerary.
"""
        )
    ]

    # First LLM call.
    response = llm.invoke(messages)

    print("Planner requested:")
    print(response.tool_calls)

    if not response.tool_calls:
        print("\nThe Planner did not request a tool.")
        return

    messages.append(response)

    # Execute every tool requested by the LLM.
    for tool_call in response.tool_calls:

        result = asyncio.run(
            call_mcp_tool(
                tool_call["name"],
                tool_call["args"],
            )
        )

        print("\nMCP result:")
        print(result)

        messages.append(
            ToolMessage(
                content=result,
                tool_call_id=tool_call["id"],
            )
        )

    # Give the MCP result back to the Planner.
    final_response = llm.invoke(messages)

    print("\nFinal Planner response:")
    print("-----------------------")
    print(final_response.content)


if __name__ == "__main__":
    main()