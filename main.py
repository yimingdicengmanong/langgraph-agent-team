"""命令行入口。

用法：python main.py "研究主题"
"""

import sys

from agent.graph import build_graph
from agent.llm import LLM

_NODE_NAMES = {
    "supervisor": "🧭 Supervisor",
    "researcher": "🔍 Researcher",
    "critic": "🧐 Critic",
    "reviser": "🔁 Reviser",
    "writer": "✍️ Writer",
}


def main() -> None:
    # Windows 控制台以 UTF-8 输出，避免中文乱码
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('用法: python main.py "研究主题"')
        sys.exit(1)

    llm = LLM()
    app = build_graph(llm)
    print(f"研究主题：{question}\n")

    # 流式执行：stream_mode="updates" 逐个节点输出
    final_report = ""
    for chunk in app.stream(
        {"question": question},
        config={"configurable": {"thread_id": "1"}},
        stream_mode="updates",
    ):
        for node, update in chunk.items():
            label = _NODE_NAMES.get(node, node)
            if node == "writer" and isinstance(update, dict) and update.get("report"):
                final_report = update["report"]

    print("\n" + "=" * 60)
    print(final_report or "（未生成报告）")


if __name__ == "__main__":
    main()
