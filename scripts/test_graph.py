from app.graph.workflow import build_graph


def main():
    graph = build_graph()

    initial_state = {
    "destination": "Rome",
    "days": 3,
    "budget": 600.0,
    "interests": ["food", "history"],
    "itinerary": "",
    "review": "",
    "final_itinerary": "",
    "revision_count": 0,
    "retrieved_context": "",
}

    print("Running LangGraph workflow...\n")

    result = graph.invoke(initial_state)

    print("\nRetrieved Context:")
    print("------------------")
    print(result["retrieved_context"])
    print("------------------")

    print("\nFinal Itinerary:")
    print("----------------")
    print(result["final_itinerary"])



if __name__ == "__main__":
    main()