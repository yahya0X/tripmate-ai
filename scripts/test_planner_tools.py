from app.llm.ollama import get_planner_llm


def main():
    llm = get_planner_llm()

    response = llm.invoke(
        """
I am planning a 3-day trip to Rome with a total budget
of €600.

Before answering, determine whether you need to use
the calculate_daily_budget tool.
"""
    )

    print("LLM response:")
    print(response)

    print("\nTool calls:")
    print(response.tool_calls)


if __name__ == "__main__":
    main()