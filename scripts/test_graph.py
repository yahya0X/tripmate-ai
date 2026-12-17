from langgraph.types import Command

from app.graph.workflow import build_graph


def main():
    graph = build_graph()

    initial_state = {
        "destination": "Rome",
        "days": 3,
        "budget": 600.0,
        "daily_budget": 0.0,
        "interests": ["food", "history"],
        "itinerary": "",
        "review": "",
        "final_itinerary": "",
        "revision_count": 0,
        "retrieved_context": "",
        "messages": [],
        "human_approved": False,
    }

    print("Running LangGraph workflow...\n")

    config = {
        "configurable": {
            "thread_id": "tripmate-test-1"
        }
    }

    result = graph.invoke(
        initial_state,
        config=config,
    )

    if "__interrupt__" in result:
        interrupt_data = result["__interrupt__"][0].value

        print("\nHuman Approval Required")
        print("-----------------------")
        print(interrupt_data["message"])
        print("\nItinerary:")
        print(interrupt_data["itinerary"])

        answer = input("\nApprove itinerary? (yes/no): ").strip().lower()

        approved = answer == "yes"

        result = graph.invoke(
            Command(resume=approved),
            config=config,
        )

    print("\nFinal Itinerary:")
    print("----------------")
    print(result["final_itinerary"])


if __name__ == "__main__":
    main()