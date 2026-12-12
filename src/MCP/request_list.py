from typing import List, Literal

from langchain.chat_models import init_chat_model
from openai import api_key
from pydantic import BaseModel, Field

from my_agent.config import get_settings

class LeaveRequestItem(BaseModel):
    employee_id: str = Field(description="직원 Id(예: EMP001)")
    leave_type: Literal["연차", "반차", "병가", "경조사"] = Field(description="휴가 유형")
    start_date: str = Field(description="휴가 시작일(YYYY-MM-DD형식)")

class LeaveRequestBatch(BaseModel):
    requests: List[LeaveRequestItem] = Field(desciption="각 휴가 신청 정보 목록")

model = init_chat_model(model_provider="openai", model="gpt-5.2", temperature = "0", api_key = get_settings().openai_api_key)

structured_model = model.with_structured_output(LeaveRequestBatch, method = "json_schema")

inquiries = """
다음 휴가 신청을 처리해주세요:

1. EMP001 직원이 12월 23일부터 연차 신청

2. EMP002 직원이 12월 25일 반차 신청

3. EMP003 직원이 12월 24일부터 병가 신청
"""

result = structured_model.invoke(inquiries)

for item in result.requests:
    print(f"[{item.employee_id}] {item.leave_type} - {item.start_date}")