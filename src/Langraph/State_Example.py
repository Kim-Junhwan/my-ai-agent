from typing import TypedDict
from unittest import result

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str
    step: int

def step_a(state: State) -> State:
    return {"text": "A 완료", "step":1}

def step_b(state: State) -> State:
    return {"text": f"{state['text']} -> B 완료", "step":2}

def step_c(state: State) -> State:
    return {"text": f"{state['text']} -> c 완료", "step": 3}

graph = StateGraph(State)
graph.add_node("step_a", step_a)
graph.add_node("step_b", step_b)
graph.add_node("step_c", step_c)

graph.add_edge(START, "step_a")
graph.add_edge("step_a", "step_b")
graph.add_edge("step_b", "step_c")
graph.add_edge("step_c", END)

app = graph.compile()
result = app.invoke({"text": "", "step": 0})
print(result)