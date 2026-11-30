
from langchain.chat_models import init_chat_model
from langchain.messages import trim_messages
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory

from my_agent.config import get_settings

chat_histories = {}

def get_chat_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in chat_histories:
        chat_histories[session_id] = InMemoryChatMessageHistory()
    return chat_histories[session_id]

trimmer = trim_messages(
    max_tokens=4,
    strategy="last",
    token_counter=len,
    include_system=True,
    start_on="human"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 친절한 HR 상담 어시스턴트입니다. 직원의 휴가, 급여, 복리후생 관련 질문에 답변합니다."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

model = init_chat_model(model_provider="openai", model="gpt-5.2", temperature=0.7, api_key = get_settings().openai_api_key)

chain = (
    {"history": lambda x: trimmer.invoke(x["history"]), "input": lambda x: x["input"]}
    | prompt
    | model
)

chain_with_history = RunnableWithMessageHistory(
    chain,
    get_chat_history,
    input_messages_key="input",
    history_messages_key="history"
)

config = {"configurable": {"session_id": "user-123"}}

print("=== 대화 1 ===")
response1 = chain_with_history.invoke({"input": "저는 개발팀 김철수입니다."}, config=config)
print(response1.text)

print("=== 대화 2 ===")
response2 = chain_with_history.invoke({"input": "연차가 며칠 남았나요?"}, config=config)
print(response2.text)

print("=== 대화 3 ===")
response3 = chain_with_history.invoke({"input": "다음 주에 3일 휴가 쓸 수 있을까요?"}, config=config)
print(response3.text)

print("=== 대화 4 ===")
response4 = chain_with_history.invoke({"input": "제가 어느 팀이었죠?"}, config=config)
print(response4.text)