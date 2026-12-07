"""各智能体节点：Supervisor / Researcher / Critic / Reviser / Writer。"""

import json
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List

from .llm import LLM, parse_json
from .state import State
from .tools import web_search


def _fmt_findings(findings: List[Dict]) -> str:
    parts = []
    for i, f in enumerate(findings or [], 1):
        parts.append(f"### {i}. {f.get('task', '')}\n{f.get('content', '')}")
    return "\n\n".join(parts) or "（暂无）"


# ---------------------------------------------------------------
# Supervisor：拆解研究主题为若干子任务
# ---------------------------------------------------------------
def make_supervisor(llm: LLM):
    def supervisor(state: State) -> Dict:
        system = (
            "你是研究主管。把研究主题拆解为 3~5 个相互独立、可并行研究的子任务。"
            '只输出 JSON：{"sub_tasks": ["子任务1", "子任务2", ...]}'
        )
        obj = parse_json(llm.invoke(system, f"研究主题：{state['question']}"))
        sub_tasks = obj.get("sub_tasks", [])
        print(f"🧭 Supervisor 拆解为 {len(sub_tasks)} 个子任务")
        for t in sub_tasks:
            print(f"   · {t}")
        return {"sub_tasks": sub_tasks, "findings": [], "revision_count": 0}

    return supervisor


# ---------------------------------------------------------------
# Researcher：并行研究每个子任务（web 搜索 + 总结）
# ---------------------------------------------------------------
def make_researcher(llm: LLM):
    def _research_one(task: str) -> Dict:
        results = web_search(task)
        snippets = "\n\n".join(
            f"[{i+1}] {r['title']}\n{r['snippet']}\n来源: {r['url']}"
            for i, r in enumerate(results)
        ) or "（无检索结果）"
        system = (
            "你是严谨的研究员。只依据给定检索结果回答，不要编造；信息不足就明确说明。"
            "输出 Markdown 摘要（200~400 字）。"
        )
        content = llm.invoke(system, f"子任务：{task}\n\n检索结果：\n{snippets}")
        return {"task": task, "content": content}

    def researcher(state: State) -> Dict:
        sub_tasks = state["sub_tasks"]
        print(f"🔍 Researcher 并行研究 {len(sub_tasks)} 个子任务…")
        with ThreadPoolExecutor(max_workers=len(sub_tasks)) as ex:
            findings = list(ex.map(_research_one, sub_tasks))
        print("   ✓ 并行研究完成")
        return {"findings": findings}

    return researcher


# ---------------------------------------------------------------
# Critic：评审研究结果，打分
# ---------------------------------------------------------------
def make_critic(llm: LLM):
    def critic(state: State) -> Dict:
        system = (
            "你是严格的评审专家。评估研究结果的完整性、准确性、深度，指出不足。"
            '只输出 JSON：{"score": 0到10的整数, "critique": "评审意见"}'
        )
        obj = parse_json(llm.invoke(
            system,
            f"研究主题：{state['question']}\n\n研究结果：\n{_fmt_findings(state['findings'])}",
        ))
        score = int(obj.get("score", 0))
        critique = obj.get("critique", "")
        print(f"🧐 Critic 评分：{score}/10")
        print(f"   意见：{critique[:80]}")
        return {"score": score, "critique": critique, "revision_count": state.get("revision_count", 0) + 1}

    return critic


# ---------------------------------------------------------------
# Reviser：根据评审意见修订研究结果
# ---------------------------------------------------------------
def make_reviser(llm: LLM):
    def reviser(state: State) -> Dict:
        system = (
            "你是资深研究员。根据评审意见修订并补全研究结果，解决指出的不足。"
            '只输出 JSON：{"findings": [{"task": "子任务", "content": "修订后的内容"}, ...]}'
        )
        obj = parse_json(llm.invoke(
            system,
            f"研究主题：{state['question']}\n\n当前结果：\n{_fmt_findings(state['findings'])}"
            f"\n\n评审意见：{state['critique']}",
        ))
        findings = obj.get("findings", state["findings"])
        print(f"🔁 Reviser 依据评审意见修订（第 {state.get('revision_count', 0)} 轮）")
        return {"findings": findings}

    return reviser


# ---------------------------------------------------------------
# Writer：撰写最终报告
# ---------------------------------------------------------------
def make_writer(llm: LLM):
    def writer(state: State) -> Dict:
        system = (
            "你是专业报告撰写者。基于研究结果撰写结构清晰的深度研究报告，"
            "使用 Markdown，包含「研究结论」「详细分析」「局限与展望」，中文输出。"
        )
        report = llm.invoke(
            system,
            f"研究主题：{state['question']}\n\n研究结果：\n{_fmt_findings(state['findings'])}",
        )
        print("✍️ Writer 生成最终报告")
        return {"report": report}

    return writer
