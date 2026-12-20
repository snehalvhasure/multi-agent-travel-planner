# Travel Planner (Multi-Agent with LangGraph)

A travel planning assistant built with LangGraph. You describe a trip in plain English, and it finds flights, searches for hotels, and writes a polished travel plan.

## Objective

To build a multi-agent workflow where each agent has one clear job (finding flights, finding hotels, planning the itinerary, polishing the answer), and together they turn a single request into a complete travel plan.

## Key features

- **Understands plain-English requests:** Works out the departure and arrival airports from text like "Plan a 5-day trip from Frankfurt to Delhi".
- **Flight search:** Fetches up to 5 flights for the route using the Aviationstack API.
- **Hotel search:** Finds hotels in the destination city using Tavily web search.
- **Parallel steps:** Flights and hotels are searched at the same time, and the itinerary starts once both are ready.
- **Itinerary and final response:** One agent drafts the itinerary and another polishes it into a clear plan.
- **Grounded answers:** The prompts tell the model to use only the flights and hotels it was given.
- **LLM call counter:** Reports how many model calls were used for each request.
- **Safe setup:** API keys live in `.env`, with a `.env.example` template for others.

## How it works

1. **Parse query:** An LLM extracts the departure airport code, arrival airport code and destination city.
2. **Flight agent:** Calls the flight API with the two airport codes.
3. **Hotel agent:** Searches the web for "Best hotels in {city}".
4. **Itinerary agent:** Writes an itinerary from the user's request, the flights and the hotels.
5. **Final agent:** Rewrites the itinerary into a clear, well-formatted plan.

Steps 2 and 3 run in parallel.

```mermaid
flowchart TD
    A[User request] --> B[Parse query]
    B --> C[Flight agent]
    B --> D[Hotel agent]
    C --> E[Itinerary agent]
    D --> E
    E --> F[Final agent]
    F --> G[Travel plan]
```

## Technologies used and purpose

| Technology | Purpose |
|---|---|
| **Python** | Main programming language for the whole project. |
| **LangGraph** | Builds the workflow as a graph of agents and runs the flight and hotel steps in parallel. |
| **LangChain** | Provides message types, the OpenAI model wrapper and structured output. |
| **OpenAI `gpt-4o-mini`** | Understands the request, writes the itinerary and polishes the final answer. |
| **Aviationstack API** | Provides flight data between two airports. |
| **Tavily** | Web search API used to find hotels. |
| **Pydantic** | Forces the model to return structured trip details (airport codes and city). |
| **Requests** | Makes the web call to the flight API. |
| **python-dotenv** | Loads the API keys from the `.env` file so they stay out of the code. |
| **Git and GitHub** | Version control and hosting for the project. |

## Project structure

```
Travel_Planner/
├── main.py              # Graph, agents and program entry point
├── tools/
│   ├── flight_tool.py   # Flight search (Aviationstack)
│   └── tavily_tool.py   # Web search (Tavily)
├── Output-samples/
│   ├── TA-1             # Screenshots of the output1
│   └── TA-2             # Screenshots of the output2
├── requirements.txt
├── .env.example         # Template for API keys
└── .gitignore
```

## Setup

1. Clone the repository and open the project folder.
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the same folder as `main.py`, using `.env.example` as a template:
   ```
   OPENAI_API_KEY=your_openai_key
   TAVILY_API_KEY=your_tavily_key
   AVIATIONSTACK_API_KEY=your_aviationstack_key
   ```
   Do not use quotes or spaces around `=`.

You need an account with each of the three services to get the keys.

## Usage

Run the program from the project folder:

```
python main.py
```

Then describe your trip, using city names for the best results:

```
Where do you want to travel? Plan a 5-day trip from Frankfurt to Delhi
```

The program prints the final travel plan and the number of LLM calls used.

## Output samples

Screenshots of the program running:

![Sample 1](Output-samples/TA-1.png)

![Sample 2](Output-samples/TA-2.png)

## Troubleshooting

Problems I ran into while building this project and how I fixed them.

### 1. `TypeError: search_flights() takes 1 positional argument but 2 were given`

**Cause:** `main.py` was updated to pass two airport codes, but `flight_tool.py` still had the old one-input version of `search_flights`.

**Solution:** Update `search_flights` to take both airport codes, and check every place that calls it.

## Limitations

- The free Aviationstack plan returns live flight data, not future schedules or prices, so the plan cannot promise bookable flights.
- Hotel information comes from short web search snippets, without prices or availability.
- If the request names only countries, the model has to guess the airports, so city names work better.
- The prompts tell the model to use only the listed flights and hotels, but its output should still be checked for invented details.
- The app has no booking feature and keeps no history between runs.

## Future improvements

- Add flight prices and hotel prices from a booking API.
- Build a simple web interface.
- Let the user set a budget and travel dates.

# Authour

Full Stack Developer | AI & Machine Learning Enthusiast | Master's Aspirant in Information Technology
