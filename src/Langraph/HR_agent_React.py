from pyexpat import model
from typing import Literal

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_community.tools import tool
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from my_agent.config import get_settings


@tool(description="예산 현황을 조회합니다.")
def check_education_budget(employee_id: str) -> str:
    return "연간 교육비 예산: 3,000,000원 / 사용: 500,000원 / 잔여: 2,500,000원"

@tool(description="교육비 금액이 고액 승인 대상인지 판단한다.")
def check_education_policy(amount: int) -> Literal["normal", "high_value"]:
    if amount >= 1_000_000:
        return "high_value"
    return "normal"

@tool(description="교육비 지원 신청서를 제출한다.")
def submit_education_request(employee_id: str, course_name: str, amount: int) -> str:
    return (
        f"{course_name} 교육비 {amount:,}원 신청이 접수되었습니다."
        "HR 포털에서 '교육비 신청 현황'을 확인 하실 수 있습니다."
    )

hitl_middleware = HumanInTheLoopMiddleware(
    interrupt_on={
        "submit_education_request": {
            "allowed_decisions": ["approve", "edit", "reject"]
        }
    }
)

checkpointer = InMemorySaver()

model = init_chat_model("openai:gpt-5.2", api_key=get_settings().openai_api_key)
agent = create_agent(
    model,
    tools=[check_education_budget, check_education_policy, submit_education_request],
    middleware=[hitl_middleware],
    checkpointer=checkpointer,
    system_prompt=("당신은 HR 부서의 교육비 지원 신청 에이전트입니다."
                   "항상 정책을 준수하며, 고액 교육비는 HR 담당자 승인 후에 진행합니다.")
)

def main():
    thread_config = {"configurable": {"thread_id": "demo-thread-1"}}

    while True:
        user_input = input("직원: ").strip()
        if not user_input:
            break

        result = agent.invoke(
            {"messages": [{"role": "user", "content": user_input}]},
            thread_config
        )

        while "__interrupt__" in result:  # 승인 대기 중인 동안 반복
            decisions = []
            for request in result["__interrupt__"][0].value["action_requests"]:
                print(f"[승인 요청] {request['name']} {request['args']}")
                if input("담당자(y/n): ").strip().lower() == "y":
                    decisions.append({"type": "approve"})
                else:
                    decisions.append({"type": "reject", "message": "담당자가 거절했습니다."})

            result = agent.invoke(Command(resume={"decisions": decisions}), thread_config)

        last = result["messages"][-1]
        print(f"에이전트: {last.text}\n")

main()