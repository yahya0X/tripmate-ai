from typing import Annotated, TypedDict
from pydantic import BaseModel, Field
from langgraph.graph.message import add_messages

class DayPlan(BaseModel):
    """
    Represents one day of the trip.
    """

    day: int
    activities: list[str] = Field(
        description="Activities planned for this day."
    )
    estimated_daily_cost: float = Field(
        description="Estimated spending for this day."
    )


class Itinerary(BaseModel):
    """
    Structured travel itinerary.
    """

    destination: str
    days: list[DayPlan]
    total_estimated_cost: float
class TripState(TypedDict):
    """
    Represents the data that moves through the TripMate workflow.
    """

    destination: str
    days: int
    budget: float
    daily_budget: float
    interests: list[str]

    itinerary: str
    review: str
    final_itinerary: str
    human_approved: bool
    retrieved_context: str

    revision_count: int

    messages: Annotated[list, add_messages]