# 🤖 LangGraph 多智能体研究团队

![CI](https://github.com/yimingdicengmanong/langgraph-agent-team/actions/workflows/ci.yml/badge.svg)

基于 **Python + LangGraph** 的多智能体深度研究系统，核心亮点是**「评审-修订」反思循环**：
研究结果先由 Critic 评审打分，不达标就自动让 Reviser 修订，循环直到达标才产出报告。

## ✨ 特性

- **🧭 Supervisor 主管**：拆解研究主题为 3~5 个可并行研究的子任务
- **🔍 Researcher 研究员**：并行检索每个子任务（web 搜索 + 总结）
- **🧐 Critic 评审**：对研究结果打分（0-10）并给出意见
- **🔁 Reviser 修订**：依据评审意见修订，**循环回 Critic 重新评审**
- **✍️ Writer 撰写**：达标后生成结构化深度报告
- **🔀 多模型路由**：DeepSeek / GPT-4o 等任意 OpenAI 兼容模型，故障自动降级

## 🏗️ 架构（LangGraph 图）

```mermaid
flowchart TD
    START([开始]) --> S[🧭 Supervisor<br/>拆解子任务]
    S --> R[🔍 Researcher<br/>并行研究]
    R --> C[🧐 Critic<br/>评审打分]
    C -->|"评分 ≥ 阈值 或 超最大修订次数"| W[✍️ Writer<br/>撰写报告]
    C -->|"不达标"| V[🔁 Reviser<br/>修订研究结果]
    V --> C
    W --> END([结束])
```

## 🔁 反思循环（本项目核心）

LangGraph 的**条件边 + 环**实现了「自我反思」：

```
Critic 评分 1/10 → Reviser 修订 → Critic 评分 8/10 → Writer 输出
```

这正是普通流水线做不到的：**系统会像人一样，对不满意的结果反复修改，直到达标**。

## 🎬 演示

`python main.py "什么是 RAG 检索增强生成"` 的实际运行（注意 Critic 评分从 1/10 提升到 8/10 的反思过程）：

![运行演示](assets/demo.png)

## 🔧 技术栈

| 分类 | 技术 |
|------|------|
| 框架 | LangGraph（StateGraph + 条件边 + 检查点 + 流式） |
| 语言 | Python 3.12 |
| 大模型 | OpenAI 兼容协议（DeepSeek / GPT-4o） |
| 检索 | Bing 搜索（可插拔） |
| 并行 | ThreadPoolExecutor（可升级为 LangGraph Send API） |

## 🚀 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env   # 填入 DEEPSEEK_API_KEY 或 OPENAI_API_KEY

python main.py "什么是 RAG 检索增强生成"
```

## 📁 目录结构

```
langgraph-agent-team/
├── main.py              # 入口（流式输出各节点）
├── agent/
│   ├── state.py         # 图状态（TypedDict）
│   ├── llm.py           # 多模型客户端（路由+降级）
│   ├── tools.py         # web 搜索工具
│   ├── nodes.py         # Supervisor/Researcher/Critic/Reviser/Writer
│   └── graph.py         # 构建 StateGraph（条件路由+反思循环+检查点）
├── docs/ARCHITECTURE.md # 架构详解
└── requirements.txt
```

## 📖 文档

- [架构详解](docs/ARCHITECTURE.md)

## 📄 License

[MIT](LICENSE)
