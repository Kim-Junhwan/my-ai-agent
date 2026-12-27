from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    request: str
    amount: int
    approved: bool
    result: str

def analyze_education_expense(state: State) -> dict:
    amount = state['amount']

    if amount >= 1000000:
        approval = interrupt(
            f"{amount:,}원 교육비 지원 신청입니다. 승인하시겠습니까? (yes/no)"
        )

        if approval == "yes":
            return {
                "approved": True,
                "result": f"{amount:,}원 교육비 지원이 승인되었습니다."
            }
        else:
            return {
                "approved": False,
                "result": "교육비 지원 신청이 거부되었습니다."
            }
    else:
        return {
            "approved": True,
            "result": f"{amount:,}원 교육비 지원이 자동 처리되었습니다."
        }

graph = StateGraph(State)
graph.add_node("analyze" ,analyze_education_expense)
graph.add_edge(START, "analyze")
graph.add_edge("analyze", END)

checkPointer = InMemorySaver()
app = graph.compile(checkpointer=checkPointer)

config = {"configurable": {"thread_id": "education-001"}}
state = {
    "request": "AWS 자격증 교육비 지원",
    "amount": 1500000,
    "approved": False,
    "result": ""
}

result = app.invoke(state, config=config)
print("상태", result)

result_resumed = app.invoke(
    Command(resume="yes"),
    config=config
)

print("최종 결과:", result_resumed["result"])