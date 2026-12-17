from enum import StrEnum
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class HRRequestState(TypedDict):
    query: str
    categoty: str
    response: str

class Node(StrEnum):
    CLASSIFY = "classify"
    ONBOARDING = "onboarding"

    LEAVE = "leave"
    BENEFIT = "benefit"
    POLICY = "policy"
    GENERAL = "general"

def classify_request(state: HRRequestState) -> dict:
    query = state["query"].lower()

    if "경조사" in query or "휴가" in query or "근태" in query:
        category = Node.LEAVE
    elif "건강검진" in query or "교육비" in query or "복지" in query:
        category = Node.BENEFIT
    elif "재택" in query or "규정" in query or "정책" in query:
        category = Node.POLICY
    elif "온보딩" in query or "계정" in query or "장비" in query:
        category = Node.ONBOARDING
    else:
        category = Node.GENERAL
    return {"categoty": category}


def route_by_category(state: HRRequestState) -> str:
    return state["categoty"]

def handle_leave(state: HRRequestState) -> dict:
    return {
        "response": "경조사 휴가는 본인 결혼 5일, 자녀 결혼 1일, 부모 사망 5일 이 부여됩니다. HR 포털에서 증빙 서류와 함께 신청하세요."
    }

def handle_benefit(state: HRRequestState) -> dict:
    return {
        "response": "건강검진은 매년 상반기에 신청 가능하며, 복지 포털에서 예약하실 수 있습니다."
    }

def handle_policy(state: HRRequestState) -> dict:
    return {
        "response": "재택근무는 주 2회까지 가능하며, 전날 17시까지 신청해야 합니다."
    }

def handle_onboarding(state: HRRequestState) -> dict:
    return {
        "response": "IT 계정은 입사일에 자동 발급되며, 장비는 총무팀에서 수령가능합니다."
    }

def handle_general(state: HRRequestState) -> dict:
    return {
        "response": "HR 센터로 문의해주세요. 담당자가 확인 후 연락드리겠습니다."
    }

graph = StateGraph(HRRequestState)

graph.add_node(Node.GENERAL, handle_general)
graph.add_node(Node.POLICY, handle_policy)
graph.add_node(Node.BENEFIT, handle_benefit)
graph.add_node(Node.LEAVE, handle_leave)
graph.add_node(Node.CLASSIFY, classify_request)
graph.add_node(Node.ONBOARDING, handle_onboarding)

graph.add_edge(START, Node.CLASSIFY)
graph.add_conditional_edges(Node.CLASSIFY, route_by_category)

graph.add_edge(Node.GENERAL, END)
graph.add_edge(Node.POLICY, END)
graph.add_edge(Node.BENEFIT, END)
graph.add_edge(Node.ONBOARDING, END)
graph.add_edge(Node.LEAVE, END)

app = graph.compile()

queries = [
    "경조사 휴가는 어떻게 신청하나요?",
    "건강검진 신청하려고 해요",
    "재택근무 규정이 궁금합니다.",
    "입사 준비중인데, IT 계정은 언제 받나요?",
    "사내 복지 제도가 궁금해요."
]

for query in queries:
    result = app.invoke({"query": query, "categoty":"", "response":""})
    print(f"요청: {result['query']}")
    print(f"분류: {result['categoty']}")
    print(f"응답: {result['response']}\n")