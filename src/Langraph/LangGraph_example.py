
from typing import TypedDict

from langgraph.graph import START, END, StateGraph


class State(TypedDict):
    query: str
    category: str
    response: str

def classify_node(state: State) -> dict:
    query = state["query"].lower()

    if "경조사" in query or "휴가" in query or "근태" in query:
        category = "leave"
    elif "건강검진" in query or "교육비" in query or "복지" in query:
        category = "benefit"
    elif "재택" in query or "규정" in query or "정택" in query:
        category = "policy"
    elif "온보딩" in query or "계정" in query or "장비" in query:
        category = "onboarding"
    else:
        category = "general"
    return {"category": category}

def respond_node(state: State) -> dict:
    category = state["category"]

    responses = {
        "leave": "경조사 휴가는 본인 결혼 5일, 자녀 결혼 1인, 부모 사망 5일이 부여. HR 포털에서 증빙 서류와 함께 신청하세요.",
        "benefit": "건강검진은 매년 상반기에 신청 가능하며, 복지 포털에서 예약하실 수 있습니다.",
        "policy": "재택근무는 주 2회 가능, 전날 17시까지 신청",
        "general": "HR 센터로 문의해주세요"
    }

    response = responses.get(category, "HR 센터로 문의해주세요.")
    return {"response": response}

graph = StateGraph(State)
graph.add_node("classify", classify_node)
graph.add_node("respond", respond_node)

graph.add_edge(START, "classify")
graph.add_edge("classify", "respond")
graph.add_edge("respond", END)

app = graph.compile()
result = app.invoke({"query": "경조사 휴가 신청하고 싶어요,."})
print(result)