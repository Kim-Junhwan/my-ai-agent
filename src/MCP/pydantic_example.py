from typing import Optional
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field


class LeaveRequest(BaseModel):
    employee_id: str = Field(description="직원 Id(예: EMP001)")
    leave_type: str = Field(description="휴가 유형: 연차, 반차, 병가, 경조사 중 하나")
    start_date: str = Field(description="휴가 시작일(YYYY-MM-DD형식)")
    end_date: str = Field(description="휴가 종료일(YYYY-MM-DD 형식)")
    reason: str = Field(description="휴가 사유를 간단히 요약")


prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 HR 시스템의 휴가 신청 정보 추출 전문가입니다. 직원의 휴가 신청 내용을 분석하여 정확하게 정보를 추출해주세요."),
    ("user", "{inquiry}")
])
model = init_chat_model(model_provider="openai", model="gpt-5.2", temperature = 0)

structured_model = model.with_structured_output(LeaveRequest)

chain = prompt | structured_model

result = chain.invoke({"inquiry": "EMP002 직원이 몸이 안 좋아서 내일부터 3일간 병가를 신청합니다."})

print(f"직원 ID: {result.employee_id}")
print(f"휴가 유형: {result.leave_type}")
print(f"시작일: {result.start_date}")
print(f"종료일: {result.end_date}")
print(f"사유: {result.reason}")