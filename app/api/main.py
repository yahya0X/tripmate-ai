# TODO:
# FastAPI application entry point.
# API endpoints will be implemented in a later phase.

from json import loads
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from langgraph.types import Command

from app.graph.workflow import build_graph


app = FastAPI(
    title="TripMate API",
    description="AI travel planning and verification assistant",
    version="1.0.0",
)

graph = build_graph()


class TripRequest(BaseModel):
    destination: str = Field(min_length=1)
    days: int = Field(gt=0, le=14)
    budget: float = Field(gt=0)
    interests: list[str] = Field(min_length=1)


class ApprovalRequest(BaseModel):
    approved: bool


@app.get("/")
def root():
    return {"message": "TripMate API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/plan")
def plan_trip(request: TripRequest):
    trip_id = str(uuid4())

    initial_state = {
        "destination": request.destination,
        "days": request.days,
        "budget": request.budget,
        "daily_budget": request.budget / request.days,
        "interests": request.interests,
        "itinerary": "",
        "review": "",
        "final_itinerary": "",
        "revision_count": 0,
        "retrieved_context": "",
        "messages": [],
        "human_approved": False,
    }

    config = {
        "configurable": {
            "thread_id": trip_id
        }
    }

    result = graph.invoke(initial_state, config=config)

    if result.get("__interrupt__"):
        interrupt_data = result["__interrupt__"][0].value

        return {
            "trip_id": trip_id,
            "status": "pending_approval",
            "message": interrupt_data["message"],
            "itinerary": loads(interrupt_data["itinerary"]),
        }

    return {
        "trip_id": trip_id,
        "status": "completed",
        "itinerary": (
            loads(result["final_itinerary"])
            if result.get("final_itinerary")
            else None
        ),
    }




@app.post("/trips/{trip_id}/approval")
def approve_trip(trip_id: str, request: ApprovalRequest):
    config = {
        "configurable": {
            "thread_id": trip_id
        }
    }

    try:
        result = graph.invoke(
            Command(resume=request.approved),
            config=config,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not resume trip: {exc}",
        ) from exc

    return {
        "trip_id": trip_id,
        "status": (
            "approved" if result.get("human_approved") else "rejected"
        ),
        "itinerary": (
            loads(result["final_itinerary"])
            if result.get("final_itinerary")
            else None
        ),
    }