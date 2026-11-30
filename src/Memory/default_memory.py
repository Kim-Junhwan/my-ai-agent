from langchain.chat_models import init_chat_model
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory
from openai import api_key

from my_agent.config import get_settings


chat_histories = {}

def get_chat_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in chat_histories:
        chat_histories[session_id] = InMemoryChatMessageHistory()
    return chat_histories[session_id]

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 친절한 HR 상담 어시스턴트입니다. 직원의 휴가, 복리후생, 인사 관련 질문에 답변합니다."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

model = init_chat_model(model_provider="openai", model="gpt-5.2", temperature=0.7, api_key = get_settings().openai_api_key)

chain = prompt | model

chain_with_history = RunnableWithMessageHistory(
    chain,
    get_chat_history,
    input_messages_key="input",
    history_messages_key="history")

config = {"configurable": {"session_id": "user-123"}}

response1 = chain_with_history.invoke(
    {"input": "저는 개발팀 김철수 입니다. 연차 잔여일수 확인하고 싶어요."},
    config = config
)

print(f"response1: {response1.text}")

response2 = chain_with_history.invoke(
    {"input": "제 이름이 뭐였죠?"},
    config=config
)

print(f"response2: {response2.text}")