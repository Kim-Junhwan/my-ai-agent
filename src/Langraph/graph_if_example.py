from enum import StrEnum
import stat
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from numpy import negative


class State(TypedDict):
    number: int
    result: str

class Node(StrEnum):
    ZERO = "ZERO"
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"

def check_number(state: State) -> str:
    number = state["number"]
    if number < 0:
        return Node.NEGATIVE
    elif number == 0:
        return Node.ZERO
    else:
        return Node.POSITIVE

def handle_negative(state: State) -> State:
    return {"number": state["number"], "result": "음수"}

def handle_zero(state: State) -> State:
    return {"number": state["number"], "result": "0"}

def handle_positive(state: State) -> State:
    return {"number": state["number"], "result":"양수"}

graph = StateGraph(State)
graph.add_node(Node.NEGATIVE, handle_negative)
graph.add_node(Node.ZERO, handle_zero)
graph.add_node(Node.POSITIVE, handle_positive)

graph.add_conditional_edges(START, check_number)
graph.add_edge(Node.POSITIVE, END)
graph.add_edge(Node.ZERO, END)
graph.add_edge(Node.NEGATIVE, END)

app = graph.compile()
# print(app.invoke({"number":5, "result":""}))
# print(app.invoke({"number":0, "result":""}))
# print(app.invoke({"number":-5, "result":""}))

for i, chunk in enumerate(app.stream({"number": 10}, stream_mode="debug"), 1):
    print(f"{i} 단계")
    print(chunk)
    print()