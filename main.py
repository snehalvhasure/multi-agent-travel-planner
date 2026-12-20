import operator
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from tools.flight_tool import search_flights
from tools.tavily_tool import tavily_search

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini")

# State
class TravelState(TypedDict):
    user_query: str
    messages: Annotated[list[AnyMessage], operator.add]

    # Filled in by the parse_query step
    origin_iata: str
    destination_iata: str
    destination_city: str

    flight_results: str
    hotel_results: str
    itinerary: str
    final_answer: str
    llm_calls: int

# Query parser: finds the route in the user's request
class TripDetails(BaseModel):
    origin_iata: str = Field(description="IATA code of the departure airport, or empty if unknown")
    destination_iata: str = Field(description="IATA code of the arrival airport, or empty if unknown")
    destination_city: str = Field(description="Name of the destination city, or empty if unknown")


parser_llm = llm.with_structured_output(TripDetails)


def parse_query(state: TravelState):
    """Work out the origin, destination and airport codes from the user query."""
    details = parser_llm.invoke(
        [
            SystemMessage(content="Extract the trip details from the user's request."),
            HumanMessage(content=state["user_query"]),
        ]
    )
    return {
        "origin_iata": details.origin_iata,
        "destination_iata": details.destination_iata,
        "destination_city": details.destination_city,
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# Flight and hotel agents (no LLM calls, so they do not add to llm_calls)
def flight_agent(state: TravelState):
    """Fetch flights for the route found by parse_query."""
    flight_data = search_flights(state["origin_iata"], state["destination_iata"])
    return {
        "flight_results": flight_data,
        "messages": [AIMessage(content="Flight information fetched.")],
    }


def hotel_agent(state: TravelState):
    """Search the web for hotels in the destination city."""
    place = state["destination_city"] or state["user_query"]
    hotel_results = tavily_search(f"Best hotels in {place}")
    return {
        "hotel_results": hotel_results,
        "messages": [AIMessage(content="Hotel information fetched.")],
    }


# Itinerary and final agents
def itinerary_agent(state: TravelState):
    """Create an itinerary from the user query, flights and hotels."""
    prompt = (
        "Create a travel itinerary using only the facts below.\n"
        f"User query: {state['user_query']}\n"
        f"Flight results: {state['flight_results']}\n"
        f"Hotel results: {state['hotel_results']}"
    )
    response = llm.invoke(
        [
            SystemMessage(content="You are a polite, expert travel planner."),
            HumanMessage(content=prompt),
        ]
    )
    return {
        "itinerary": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


def final_agent(state: TravelState):
    """Polish the itinerary into the final response."""
    prompt = (
        "Rewrite this into a clear, well-formatted travel plan. "
        "Do not add flights or hotels that are not listed.\n"
        f"Flight results: {state['flight_results']}\n"
        f"Hotel results: {state['hotel_results']}\n"
        f"Itinerary: {state['itinerary']}"
    )
    response = llm.invoke([HumanMessage(content=prompt)])
    return {
        "final_answer": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# Graph: flights and hotels run in parallel, then the itinerary waits for both
graph = StateGraph(TravelState)

graph.add_node("parse_query", parse_query)
graph.add_node("flight_agent", flight_agent)
graph.add_node("hotel_agent", hotel_agent)
graph.add_node("itinerary_agent", itinerary_agent)
graph.add_node("final_agent", final_agent)

graph.add_edge(START, "parse_query")
graph.add_edge("parse_query", "flight_agent")
graph.add_edge("parse_query", "hotel_agent")
graph.add_edge(["flight_agent", "hotel_agent"], "itinerary_agent")
graph.add_edge("itinerary_agent", "final_agent")
graph.add_edge("final_agent", END)

app = graph.compile()

def main():
    user_query = input("Where do you want to travel? ").strip()
    if not user_query:
        print("Please enter your travel plan.")
        return

    result = app.invoke({"user_query": user_query, "messages": [], "llm_calls": 0})

    print("\n" + result["final_answer"])
    print(f"\nLLM calls used: {result['llm_calls']}")


if __name__ == "__main__":
    main()
