import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import InMemorySaver


class State(TypedDict):
    messages: Annotated[list[str], operator.add]
    user_name: str

def response_node(state: State) -> dict:
    last_message = state['messages'][-1]
    user_name = state.get("user_name", "직원")
    if "안녕" in last_message:
        response = f"안녕하세요, {user_name}님. 무엇을 도와드릴까요?"
    elif "이름" in last_message:
        response = f"네, {user_name}님과 대화하고 있습니다."
    else:
        response = "무엇을 도와드릴까요?"
    return {"messages": [response]}

graph = StateGraph(State)
graph.add_node("respond", response_node)
graph.add_edge(START, "respond")
graph.add_edge("respond", END)

checkpointer = InMemorySaver()
app = graph.compile(checkpointer=checkpointer)

config_alice = {"configurable": {"thread_id": "user-alice"}}
result1 = app.invoke({
    "messages": ["안녕하세요"], "user_name": "Alice"
}, config_alice)

print("Alice 세션:")
print(result1["messages"][-1])

result2 = app.invoke(
    {"messages": ["내 이름이 뭐였죠?"]},
    config_alice
)

print(result2["messages"][-1])

config_bob ={"configurable": {"thread_id": "user-bob"}}
result3 = app.invoke(
    {"messages": ["안녕"], "user_name": "Bob"},
    config_bob
)

print("Bob 세션:")
print(result3["messages"][-1])