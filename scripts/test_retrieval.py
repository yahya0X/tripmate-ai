from app.rag.vector_store import (
    create_vector_store,
    search_vector_store,
)


def test_query(collection, query: str):
    print(f"\nQuery: {query}")
    print("-" * 50)

    results = search_vector_store(
        collection,
        query,
        number_of_results=3,
    )

    if not results:
        print("\nNo relevant documents found.")
    else:
         for index, result in enumerate(results, start=1):
             print(f"\nResult {index}")
             print(f"Distance: {result['distance']}")
             print(result["document"])

def main():
    collection = create_vector_store()

    queries = [
    "What should I visit if I like ancient Roman history?",
    "Where can I find restaurants and evening atmosphere?",
    "What is the best ski resort in Switzerland?",
]

    for query in queries:
        test_query(collection, query)


if __name__ == "__main__":
    main()