import operator
from typing import Annotated

from langchain_protocol import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class State(TypedDict):
    topics: list[str]
    results: Annotated[list[str], operator.add]

class WorkerState(TypedDict):
    topic: str

def distribute_work(state: State) -> list[Send]:
    return [Send("research", {"topics": t}) for t in state["topics"]]

def research(state: State) -> dict:
    return {"results": [f"{state['topics']} 조사 완료"]}

graph = StateGraph(State)
graph.add_node("research", research)

graph.add_conditional_edges(START, distribute_work, ["research"])
graph.add_edge("research", END)

app = graph.compile()
result = app.invoke({"topics":["AI", "블록체인"], "results":[]})
print(result["results"])