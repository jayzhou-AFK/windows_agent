# 📁 本地文件智能管家 (AI Agent)

> **一句话简介**：一款基于 LLM Function Calling 与 Planner-Executor 架构的个人智能助手，支持自然语言驱动的本地文件管理与外部 API 调用，具备长短期记忆与内部思考可视化能力。

<p align="center">
  <img src="docs/demo.gif" alt="Demo 演示" width="800">
</p>

## ✨ 项目功能
- **🗣️ 自然语言交互**：支持通过自然语言（如：“帮我看看 D 盘里的备忘.txt 写了啥”）直接操作。
- **🛠️ 工具调用能力**：基于 LLM 的 Function Calling 机制，无缝接入本地文件读取、天气查询等外部工具。
- **🧠 上下文记忆**：采用“滑动窗口 + 摘要压缩”策略，并持久化至本地 JSON，彻底解决多轮对话的“失忆”问题。
- **🤖 多 Agent 协作**：解耦“规划”与“执行”。Planner 仅拆解任务（无工具权限），Executor 实际动手干活，降低复杂任务出错率。
- **🛡️ 工业级鲁棒性**：封装 API 重试机制与 UI 异常兜底，任何接口超时或工具报错都不会导致系统崩溃。
- **👁️ 过程可视化**：侧边栏实时展示 Agent 的思考路径与工具执行日志。

## 🏗️ 技术架构

```mermaid
graph TD
    A[用户输入 UI] --> B(Streamlit 前端)
    B --> C[记忆模块 Memory]
    B --> D[Plan Agent]
    D -- 拆解任务 JSON --> E[Executor Agent]
    E -- 决定调用 --> F[Function Calling Schema]
    F --> G[本地工具: 文件读取/天气API]
    G -- 返回结果字符串 --> E
    E -- 整合最终回复 --> B
    B --> H[侧边栏思考过程日志]