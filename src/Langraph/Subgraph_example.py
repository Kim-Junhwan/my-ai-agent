from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class MainState(TypedDict):
    query: str
    result: str

class SubState(TypedDict):
    input: str
    output: str

def validate_payment(state: SubState) -> SubState:
    return {"input": state["input"], "output": "검증 완료"}

def process_refund(state: SubState) -> SubState:
    return {"input": state["input"], "output": f"{state['output']} -> 환불 처리 완료"}

sub_graph = StateGraph(SubState)
sub_graph.add_node("validate", validate_payment)
sub_graph.add_node("refund", process_refund)
sub_graph.add_edge(START, "validate")
sub_graph.add_edge("validate", "refund")
sub_graph.add_edge("refund", END)
sub_app = sub_graph.compile()

def prepare(state: MainState) -> dict:
    return {"query": state["query"], "result": ""}

def call_subgraph(state: MainState) -> dict:
    sub_result = sub_app.invoke({"input": state["query"], "output":""})
    return {"query": state["query"], "result": sub_result["output"]}

def finalize(state: MainState) -> dict:
    return {"query": state["query"], "result": f"[완료] {state["result"]}"}

main_graph = StateGraph(MainState)
main_graph.add_node("prepare", prepare)
main_graph.add_node("payment_process", call_subgraph),
main_graph.add_node("finalize", finalize)

main_graph.add_edge(START, "prepare")
main_graph.add_edge("prepare", "payment_process")
main_graph.add_edge("payment_process", "finalize")
main_graph.add_edge("finalize", END)

app = main_graph.compile()
result = app.invoke({"query": "환불요청", "result":""})
print(result["result"])