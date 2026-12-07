"""构建 LangGraph 图：Supervisor → Researcher → Critic ⇄ Reviser → Writer。"""

import os
from typing import Dict, List

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .llm import LLM
from .nodes import (
    make_critic,
    make_researcher,
    make_reviser,
    make_supervisor,
    make_writer,
)
from .state import State


def _threshold() -> int:
    return int(os.getenv("QUALITY_THRESHOLD", "7"))


def _max_revisions() -> int:
    return int(os.getenv("MAX_REVISIONS", "3"))


def build_graph(llm: LLM):
    """构建并编译 StateGraph（带内存检查点，支持反思循环）。"""
    graph = StateGraph(State)

    graph.add_node("supervisor", make_supervisor(llm))
    graph.add_node("researcher", make_researcher(llm))
    graph.add_node("critic", make_critic(llm))
    graph.add_node("reviser", make_reviser(llm))
    graph.add_node("writer", make_writer(llm))

    graph.add_edge(START, "supervisor")
    graph.add_edge("supervisor", "researcher")
    graph.add_edge("researcher", "critic")
    # 条件路由：达标 → Writer；不达标 → Reviser（反思循环）
    graph.add_conditional_edges(
        "critic",
        _route,
        {"writer": "writer", "reviser": "reviser"},
    )
    graph.add_edge("reviser", "critic")
    graph.add_edge("writer", END)

    return graph.compile(checkpointer=MemorySaver())


def _route(state: State) -> str:
    """评审通过或超过最大修订次数 → 撰写；否则 → 修订。"""
    if state.get("score", 0) >= _threshold() or state.get("revision_count", 0) >= _max_revisions():
        return "writer"
    return "reviser"
