# 架构详解

## 1. 为什么用 LangGraph

LangGraph 是 LangChain 出品的**图状态机**框架，把智能体编排建模为「节点 + 边 + 状态」：

- **节点**：每个节点是一个智能体（函数），接收状态、返回状态更新
- **边**：数据流与控制流
- **条件边**：根据状态动态决定下一步（本项目 Critic 的路由）
- **环**：支持循环（本项目的「评审→修订」反思循环）
- **检查点**：状态持久化，可中断、恢复、回溯

相比手写编排（如 Promise.all / for 循环），LangGraph 提供**可观测、可恢复、可回溯**的生产级能力。

## 2. 图结构

```mermaid
flowchart LR
    S[Supervisor] --> R[Researcher]
    R --> C[Critic]
    C -->|达标| W[Writer]
    C -->|不达标| V[Reviser]
    V --> C
```

### 状态（State）

```python
class State(TypedDict):
    question: str          # 研究主题
    sub_tasks: List[str]   # 拆解的子任务
    findings: List[Dict]   # 研究员发现
    critique: str          # 评审意见
    score: int             # 评审分数
    revision_count: int    # 修订次数
    report: str            # 最终报告
```

### 条件路由

```python
def route(state):
    if state["score"] >= 7 or state["revision_count"] >= 3:
        return "writer"    # 达标或超限 → 撰写
    return "reviser"       # 否则 → 修订（循环）
```

## 3. 反思循环（核心）

1. Critic 对研究结果打分并给意见
2. 条件边判断：分数 ≥ 阈值（默认 7）或修订次数 ≥ 上限（默认 3）→ Writer
3. 否则 → Reviser 依据意见修订 → 回到 Critic 重新评审

实测案例：

| 轮次 | Critic 评分 | 结果 |
|------|------------|------|
| 1 | 1/10 | 检索结果不足 → 触发 Reviser |
| 2 | 8/10 | 达标 → Writer 输出 |

## 4. 并行研究

`researcher` 节点内部用 `ThreadPoolExecutor` 并行执行多个子任务的研究。
可进一步升级为 LangGraph 的 **Send API** 实现图内动态 fan-out / fan-in。

## 5. 多模型路由

`agent/llm.py` 中 `LLM` 类按「默认模型优先」顺序尝试，失败自动降级。
所有模型走 OpenAI 兼容协议，可接入 DeepSeek / GPT-4o / 通义千问 / 私有模型。

## 6. 检查点与流式

- **检查点**：`MemorySaver` 保存每一步状态，同一 `thread_id` 可恢复/回溯
- **流式**：`app.stream(..., stream_mode="updates")` 逐节点输出，实时展示每个智能体的执行

## 7. 扩展点

- **新智能体**：在 `nodes.py` 新增节点函数，在 `graph.py` 注册并连线
- **图内并行**：改用 `Send` API 实现动态 fan-out
- **持久化检查点**：替换 `MemorySaver` 为 SQLite/Postgres 检查点
- **人工介入**：在 Critic 后加 `interrupt()` 实现 human-in-the-loop 审批
