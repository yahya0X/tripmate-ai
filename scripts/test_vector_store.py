from app.rag.vector_store import create_vector_store


def main():
    print("First call:")
    collection = create_vector_store()
    print(f"Documents in collection: {collection.count()}")

    print("\nSecond call:")
    collection = create_vector_store()
    print(f"Documents in collection: {collection.count()}")


if __name__ == "__main__":
    main()