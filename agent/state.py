"""图状态定义。"""

from typing import Dict, List, TypedDict


class State(TypedDict):
    """LangGraph 共享状态。"""

    question: str            # 研究主题
    sub_tasks: List[str]     # Supervisor 拆解的子任务
    findings: List[Dict]     # [{"task": str, "content": str}] 研究员发现
    critique: str            # Critic 评审意见
    score: int               # Critic 评分（0-10）
    revision_count: int      # 已修订次数
    report: str              # 最终报告
