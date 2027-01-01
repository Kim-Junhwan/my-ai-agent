from typing import List

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_community.tools import tool
from openai import api_key

from my_agent.config import get_settings


model = init_chat_model(model_provider="openai", model="gpt-5.2", api_key=get_settings().openai_api_key)

@tool(description="직원의 연차 잔여일수를 반환합니다.")
def get_leave_balance(employee_id: str) -> str:
    return "총 15일 중 5일 사용, 잔역 10일"

leave_tools: List = [get_leave_balance]
leave_agent = create_agent(
    model = model,
    tools = leave_tools,
    name = "leave_agent",
    system_prompt = ("당신은 연차 및 휴가 담당 에이전트입니다." "연차, 월차, 반차, 경조휴가, 휴가 신청 등에 대해서만 답변하세요." "질문이 연차 도메인과 무관하면, '연차 관련 질문이 아닙니다'라고 답변하세요.")
)

@tool(description="복리후생 혜택의 기본 정보 요약을 반환합니다.")
def get_benefit_info(benefit_type: str) -> str:
    if "건강검진" in benefit_type:
        return "매년 상반기(3~6월) 신청 가능, 종합 건강검진 전액 지원"
    return "복지 포인트 연 300만원 한도, 교육비/의료비/여가 비용 사용 가능"

benefit_tools: List = [get_benefit_info]
benefit_agent = create_agent(
    model=model,
    tools=benefit_tools,
    name="benefit_agent",
    system_prompt=("당신은 복리후생 전문가입니다." "건강검진, 교육비, 복지 포인트, 의료비 지원 등에 대해서만 답변하세요" "질문이 복리후생 도메인과 무관하면, '복리후생 관련 질문이 아닙니다.'라고 답하세요")
)