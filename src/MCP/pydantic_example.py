from typing import Optional
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class LeaveRequest(BaseModel):
    employee_id: str = Field(description="직원 Id(예: EMP001)")
    leave_type: str = Field(description="휴가 유형: 연차, 반차, 병가, 경조사 중 하나")
    start_date: str = Field(description="휴가 시작일(YYYY-MM-DD형식)")
    end_date: str = Field(description="휴가 종료일(YYYY-MM-DD 형식)")
    reason: str = Field(description="휴가 사유를 간단히 요약")


model = init_chat_model(model_provider="openai", model="gpt-5.2")

structured_model = model.with_structured_output(LeaveRequest)

inquiry = "EMP001 직원이 2024년 12월 23일부터 12월 27일까지 가족 여행으로 연차 신청합니다."

result = structured_model.invoke(inquiry)

print(f"직원 ID: {result.employee_id}")
print(f"휴가 유형: {result.leave_type}")
print(f"시작일: {result.start_date}")
print(f"종료일: {result.end_date}")
print(f"사유: {result.reason}")