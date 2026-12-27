from typing import List

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_community.tools import tool
from openai import api_key

from my_agent.config import get_settings


@tool(description="직원 ID를 받아 해당 직원의 연차 잔여 일수를 조회합니다.")
def check_leave_balance(employee_id: str) -> str:
    return "총 15일 중 3일 사용, 잔여 12일"

@tool(description="직원 ID, 연차 시작일, 일수를 받아 연차를 신청 및 신청 정보를 받습니다.")
def submit_leave_request(employee_id: str, start_date: str, days: int) -> str:
    request_id = f"REQ_2024-{hash(employee_id + start_date) % 1000:03d}"
    return f"신청번호 {request_id}로 연차 신청 완료"

@tool(description="사내 내규를 조회합니다.")
def search_policy(keyword: str) -> str:
    return f"'{keyword}' 관련 정택: 연차는 입사 1년 후 15일 부여됩니다."

tools: List = [check_leave_balance, submit_leave_request, search_policy]

model = init_chat_model("openai:gpt-5.2", api_key=get_settings().openai_api_key)
agent = create_agent(
    model,
    tools=tools,
)

for event in agent.stream(
    {"messages": ["user", "연차 신청 방법 알려줘"]},
    stream_mode="values"
):
    last_message = event["messages"][-1]
    print(last_message.text)
