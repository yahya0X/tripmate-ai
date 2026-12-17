from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage
from langgraph.types import interrupt
from app.graph.state import TripState
from app.llm.ollama import get_planner_llm
from app.mcp.client import create_mcp_budget_tool
from app.llm.ollama import get_llm
from langgraph.checkpoint.memory import MemorySaver
from app.rag.vector_store import (
    create_vector_store,
    search_vector_store,
)

mcp_tools = [
    create_mcp_budget_tool(),
]

mcp_tool_node = ToolNode(mcp_tools)

def route_after_planner(state: TripState) -> str:
    """
    Determines whether the Planner requested
    an MCP tool.
    """

    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "mcp_tools"

    return "reviewer"

def retriever_node(state: TripState) -> TripState:
    """
    Retrieves relevant travel knowledge for the trip.
    """

    print("Retriever node is running...")

    collection = create_vector_store()

    query = (
        f"{state['destination']} "
        f"{' '.join(state['interests'])} "
        f"travel itinerary"
    )

    retrieved_results = search_vector_store(
    collection,
    query,
    number_of_results=3,
)

    documents = [
    result["document"]
    for result in retrieved_results
]

    if documents:
        context = "\n\n".join(documents)
    else:
        context = "No relevant travel knowledge was found."

    

    print("\nRetrieved Knowledge:")
    print("--------------------")
    print(context)
    print("--------------------\n")

    return {
        **state,
        "retrieved_context": context,
    }

def build_planner_prompt(state: TripState) -> str:
    """
    Builds the Planner prompt from the current trip state.
    """

    return f"""
You are TripMate's travel planning agent.

Create a travel itinerary that follows the requirements EXACTLY.

TRIP REQUIREMENTS
Destination: {state['destination']}
Number of days: {state['days']}
Total budget: €{state['budget']:.2f}
Interests: {', '.join(state['interests'])}

IMPORTANT RULES

1. The destination MUST be {state['destination']}.
2. Create EXACTLY {state['days']} days.
3. Every day must contain at least one activity.
4. The itinerary must reflect these interests:
   {', '.join(state['interests'])}
5. Keep the total estimated cost at or below €{state['budget']:.2f}.
6. Use the retrieved knowledge below for factual recommendations.
7. Do not invent attractions that are not supported by the retrieved knowledge.
8. If reviewer feedback exists, correct every issue mentioned by the reviewer.
9. Do not change the destination or number of days during a revision.

RETRIEVED KNOWLEDGE

{state['retrieved_context']}

REVIEWER FEEDBACK

{state['review']}

Create the final structured itinerary now.
"""


def planner_node(state: TripState) -> TripState:
    """
    Planner agent that can use MCP tools and
    produce a structured itinerary.
    """

    print("Planner node is running...")

    llm = get_planner_llm()
    messages = [
        HumanMessage(
            content=build_planner_prompt(state)
        )
    ]

    response = llm.invoke(messages)

    raw_message = response["raw"]

    if raw_message.tool_calls:
        return {
            **state,
            "messages": [raw_message],
        }

    itinerary = response["parsed"]

    return {
    **state,
    "messages": [raw_message],
    "itinerary": itinerary.model_dump_json(indent=2),
    "revision_count": state["revision_count"] + 1,
}
def reviewer_node(state: TripState) -> TripState:
    """
    Reviews the itinerary against the trip requirements.
    """

    print("Reviewer node is running...")

    llm = get_llm()

    prompt = f"""
You are a strict but fair travel itinerary reviewer.

Only request a revision when a requirement is actually violated.

Review this itinerary:

--- Itinerary ---
{state['itinerary']}
--- End Itinerary ---

Trip requirements:

Destination: {state['destination']}
Number of days: {state['days']}
Total budget: €{state['budget']:.2f}
Interests: {', '.join(state['interests'])}

Retrieved travel knowledge:

--- Knowledge ---
{state['retrieved_context']}
--- End Knowledge ---

Check these requirements:

1. The destination must be {state['destination']}.

2. The itinerary must contain exactly {state['days']} days.

3. The total estimated cost must be less than or equal to
   €{state['budget']:.2f}.
   Spending less than the available budget is completely acceptable
   and must NOT cause a revision.

4. The itinerary must reflect the requested interests.
   For food-related interests, recommendations such as restaurants,
   cafes, or food experiences supported by the retrieved knowledge
   are sufficient.

5. Specific recommendations must be supported by the retrieved
   knowledge.

If every requirement is satisfied, start your response with:

APPROVED

If any requirement is actually violated, start your response with:

NEEDS_REVISION

Then briefly explain your decision.
"""

    response = llm.invoke(prompt)

    review = response.content

    print("\nReviewer Decision:")
    print("------------------")
    print(review)
    print("------------------\n")

    if "APPROVED" in review.upper():
        final_itinerary = state["itinerary"]
    else:
        final_itinerary = ""

    return {
        **state,
        "review": review,
        "final_itinerary": final_itinerary,
    }
def human_approval_node(state: TripState) -> TripState:
    """
    Pauses the workflow and asks for human approval.
    """

    print("\nHuman Approval Required")
    print("-----------------------")
    print(state["itinerary"])

    approval = interrupt(
        {
            "message": "Do you approve this itinerary?",
            "itinerary": state["itinerary"],
        }
    )

    approved = bool(approval)

    return {
        **state,
        "human_approved": approved,
        "final_itinerary": (
            state["itinerary"]
            if approved
            else ""
        ),
    }
def route_after_review(state: TripState) -> str:
    """
    Routes the workflow after the Reviewer.
    """

    review = state["review"].upper()

    if "APPROVED" in review:
        return "human_approval"

    if state["revision_count"] >= 2:
        return "end"

    return "planner"

def build_graph():
    graph = StateGraph(TripState)

    graph.add_node("retriever", retriever_node)
    graph.add_node("planner", planner_node)
    graph.add_node("mcp_tools", mcp_tool_node)
    graph.add_node("reviewer", reviewer_node)
    graph.add_node("human_approval", human_approval_node)

    graph.add_edge(START, "retriever")
    graph.add_edge("retriever", "planner")

    graph.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "mcp_tools": "mcp_tools",
            "reviewer": "reviewer",
        },
    )

    graph.add_edge("mcp_tools", "planner")

    graph.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "planner": "planner",
            "human_approval": "human_approval",
            "end": END,
        },
    )

    graph.add_edge("human_approval", END)

    checkpointer = MemorySaver()

    return graph.compile(
        checkpointer=checkpointer
    )