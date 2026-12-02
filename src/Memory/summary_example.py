from langchain.chat_models import init_chat_model
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory
from my_agent.config import get_settings

chat_histories = {}

def get_chat_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in chat_histories:
        chat_histories[session_id] = InMemoryChatMessageHistory()
    return chat_histories[session_id]

def summarize_conversation(messages, model) -> str:
    if len(messages) == 0:
        return ""

    conversation = "\n".join([
        f"{'사용자' if m.type == 'human' else 'AI'} : {m.text}"
        for m in messages
    ])

    prompt = f"다음 대화의 핵심 정보를 한 문장으로 요약해 주세요:\n{conversation}"
    response = model.invoke(prompt)
    return response.text

model = init_chat_model(model_provider="openai", model="gpt-5.2", temperature=0.7, api_key = get_settings().openai_api_key)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 친절한 HR 상담 어시스턴트입니다. 직원의 휴가, 급여, 복리후생 관련 질문에 답합니다. \n{summary}"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

chain_with_history = RunnableWithMessageHistory(
    prompt | model,
    get_chat_history,
    input_messages_key="input",
    history_messages_key="history"
)

session_id = "user-123"
config = {"configurable": {"session_id": session_id}}

chain_with_history.invoke({
    "input": "저는 개발팀 김철수 입니다.",
    "summary": ""
}, config=config)

chain_with_history.invoke({"input":"연차 12일 남았고, 다음 달 3일 휴가 계획 중이에요.", "summary": ""}, config=config)

summary = summarize_conversation(get_chat_history(session_id).messages, model=model)
print(f"요약: {summary}")

chat_histories[session_id] = InMemoryChatMessageHistory()
response = chain_with_history.invoke(
    {"input": "내 정보를 알려줘.", "summary": f"이전 대화 요약: {summary}"},
    config=config
)
print(response.text)