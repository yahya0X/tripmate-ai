from app.graph.state import TripState


def main():
    trip: TripState = {
        "destination": "Rome",
        "days": 3,
        "budget": 600.0,
        "interests": ["food", "history"],
        "itinerary": ""
    }

    print("Trip State:")
    print(f"Destination: {trip['destination']}")
    print(f"Days: {trip['days']}")
    print(f"Budget: ${trip['budget']}")
    print(f"Interests: {', '.join(trip['interests'])}")
    print(f"Itinerary: {trip['itinerary']}")


if __name__ == "__main__":
    main()