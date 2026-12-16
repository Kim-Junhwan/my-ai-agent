from typing import TypedDict

from asyncio import graph

from langgraph.graph import StateGraph


class State(TypedDict):
    message: str
    count: int

def greet(state: State) -> State:
    return {"message": "안녕하세요!", "count": state["count"]+1}

def process(state: State) -> State:
    return {"message": f"{state['message']} 처리 완료", "count": state["count"]+1}

def finish(state: State) -> State:
    return {"message": f"{state['message']} (총 {state['count']}단계)", "count":state["count"]}

graph = StateGraph(State)
graph.add_node("greet", greet)
graph.add_node("process", process)
graph.add_node("finish", finish)