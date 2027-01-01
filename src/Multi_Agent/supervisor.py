from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from langgraph_supervisor import create_supervisor

from Multi_Agent.domain_agents import leave_agent, benefit_agent
from my_agent.config import get_settings


agents = [leave_agent, benefit_agent]
model = init_chat_model(model_provider="openai", model="gpt-5.2", api_key=get_settings().openai_api_key)

supervisor_prompt = """
당신은 HR 살담용 멀티 에이전트 시스템 라우터입니다.

- 직원 질문을 읽고, 연차/복리후생 중 어떤 에이전트가 적합한지 판단합니다.
- 필요하면 에이전트에게 작업을 맡기고, 그 결과를 읽고 다음 액션을 정합니다.
- 직원이 이해하기 쉬운 하나의 최종 답변만 전달합니다.
- 어떤 에이전트도 적합하지 않으면, 'HR 담당자가 도와드리겠습니다.'라고 답합니다.
"""

supervisor = create_supervisor(
    agents=agents,
    model = model,
    prompt=supervisor_prompt
).compile()

leave_question = HumanMessage(content="부모님 칠순에 경조휴가를 쓸 수 있나요?")
result = supervisor.invoke({"messages": [leave_question]})
final_messages = result["messages"]

print("===최종응답===")
print(final_messages[-1].text)

benefit_question = HumanMessage(content="건강검진은 언제 신청할 수 있나요?")
result2 = supervisor.invoke({"messages": [benefit_question]})
final_messages2 = result2["messages"]
print("===최종응답2===")
print(final_messages2[-1].text)