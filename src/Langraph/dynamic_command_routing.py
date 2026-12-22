from typing import Literal, TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

class State(TypedDict):
    value: str
    path: str

def router_node(state: State) -> Command[Literal["process_a", "process_b"]]:
    if "urgent" in state["value"]:
        return Command(
            update= {"path": "urgent_path"},
            goto = "process_a"
        )
    else:
        return Command(
            update= {"path": "normal_path"},
            goto="process_b"
        )

def process_a(state: State) -> dict:
    return {"value": f"{state['value']} -> A 처리 완료"}

def process_b(state: State) -> dict:
    return {"value": f"{state['value']} -> B 처리 완료"}

graph = StateGraph(State)
graph.add_node("router", router_node)
graph.add_node("process_a", process_a)
graph.add_node("process_b", process_b)

graph.add_edge(START, "router")
graph.add_edge("process_a", END)
graph.add_edge("process_b", END)

app = graph.compile()
print(app.invoke({"value": "urgent 요청", "path":""}))