from typing import TypedDict


class TripState(TypedDict):
    """
    Represents the data that moves through the TripMate workflow.
    """

    destination: str
    days: int
    budget: float
    interests: list[str]

    itinerary: str
    review: str
    final_itinerary: str

    retrieved_context: str

    revision_count: int