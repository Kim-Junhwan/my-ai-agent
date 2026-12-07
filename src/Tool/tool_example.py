
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_community.tools import Tool
from langchain_core.tools import tool

from my_agent.config import get_settings

@tool(description="직원 ID를 받아 해당 직원의 연차 잔여 일수를 조회합니다. 관리자 이상 등급의 사용자만 조회할 수 있습니다.")
def check_leave_balance(employee_id: str) -> dict:
    total_leave = 15
    used_leave = 3

    return {
        "status": "success",
        "data": {
            "employee_id": employee_id,
            "total_days": total_leave,
            "used_days": used_leave,
            "remaining_days": total_leave - used_leave,
        }
    }

def execute_tool(message: AIMessage, tools: dict[str, Tool]) -> list[ToolMessage]:
    results: list[ToolMessage] = []

    for call in message.tool_calls:
        tool = tools[call["name"]]
        try:
            output = tool.invoke(call["args"])
        except Exception as e:
            output = {"status": "error", "message": str(e)}

        results.append(
            ToolMessage(content=str(output), tool_call_id=call["id"])
        )
    return results

chat_model =  init_chat_model(
    model_provider="openai",
    model="gpt-5.2",
    api_key = get_settings().openai_api_key)

model_with_tool = chat_model.bind_tools(tools=[check_leave_balance])
system_message = SystemMessage(content="이 직원의 등급은 일반 직원입니다.")
user_request = HumanMessage(content="직원 EMP001의 연차 잔여일수 알려줘.")
ai_message = model_with_tool.invoke(input=[system_message, user_request])

print("일반 답변: ",ai_message.text)
print("호출 정보:", ai_message.tool_calls)

tool_response = execute_tool(ai_message, tools={"check_leave_balance": check_leave_balance})
print("연차 조회 실행 결과", tool_response)

final_response = model_with_tool.invoke(input=[user_request, ai_message] + tool_response)

print("최종 응답: ", final_response.text)
