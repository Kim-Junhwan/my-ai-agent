from email import message
import operator
from typing import Annotated, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, MessagesState, StateGraph
from openai import api_key

from my_agent.config import get_settings


class State(TypedDict):
    messages: list[str]

def chatbot_node(state: State) -> dict:
    messages = state["messages"]

    model = init_chat_model(model_provider="openai", model="gpt-5.2", api_key=get_settings().openai_api_key)
    response = model.invoke(messages[-1])

    return {"messages": messages + [response.text]}

graph = StateGraph(State)

graph.add_node("chatbot", chatbot_node)

graph.add_edge(START, "chatbot")
graph.add_edge("chatbot", END)

app = graph.compile()

result = app.invoke({"messages": ["안녕하세요"]})
print(result["messages"])