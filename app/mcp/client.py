import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


server_params = StdioServerParameters(
    command="uv",
    args=[
        "run",
        "--with",
        "mcp==2.1.1",
        "mcp",
        "run",
        "app/mcp/server.py",
    ],
)
async def get_mcp_tools():
    """
    Connects to the MCP server and returns
    the tools exposed by that server.
    """

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            tools_result = await session.list_tools()

            return tools_result.tools

async def call_mcp_tool(
    tool_name: str,
    arguments: dict,
):
    """
    Calls a tool on the MCP server.
    """

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments,
            )

            return result.content[0].text
def create_mcp_budget_tool():
    """
    Creates a LangChain tool that executes
    the budget calculator through MCP.
    """

    from langchain_core.tools import StructuredTool

    def calculate_budget(
        total_budget: float,
        number_of_days: int,
    ) -> str:
        """
        Calculates the daily budget using the MCP server.
        """

        return asyncio.run(
            call_mcp_tool(
                "calculate_daily_budget",
                {
                    "total_budget": total_budget,
                    "number_of_days": number_of_days,
                },
            )
        )

    return StructuredTool.from_function(
        func=calculate_budget,
        name="calculate_daily_budget",
        description=(
            "Calculate the daily travel budget. "
            "Use this when you need to determine "
            "how much money is available per day."
        ),
    )
async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            tools_result = await session.list_tools()

            print("Available MCP tools:")

            for tool in tools_result.tools:
                print(f"- {tool.name}")

            tool_names = [
                tool.name
                for tool in tools_result.tools
            ]

            if "calculate_daily_budget" not in tool_names:
                print("\nBudget calculator tool was not found.")
                return

            result = await session.call_tool(
                "calculate_daily_budget",
                arguments={
                    "total_budget": 600,
                    "number_of_days": 4,
                },
            )

            print("\nMCP tool result:")
            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())