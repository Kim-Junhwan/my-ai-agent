import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    query: str
    results: Annotated[list[str], operator.add]

def search_web(state: State) -> dict:
    return {"results": ["웹 검색 결과"]}

def search_db(state: State) -> dict:
    return {"results": ["DB 검색 결과"]}

def search_docs(state: State) -> dict:
    return {"results": ["문서 검색 결과"]}

def combine(state: State) -> dict:
    return {"results": [f"통합: {','.join(state['results'])}"]}

graph = StateGraph(State)
graph.add_node("web", search_web)
graph.add_node("db", search_db)
graph.add_node("docs", search_docs)
graph.add_node("combine", combine)

graph.add_edge(START, "web")
graph.add_edge(START, "db")
graph.add_edge(START, 'docs')

graph.add_edge("web", "combine")
graph.add_edge("db", "combine")
graph.add_edge("docs", "combine")
graph.add_edge("combine", END)

app = graph.compile()
result = app.invoke({"query": "AI 트렌드", "results": []})
print(result["results"])