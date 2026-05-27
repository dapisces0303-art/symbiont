# Hermes Agent · NousResearch 精读

> 仓库：https://github.com/nousresearch/hermes-agent
> 量级：单周新增 32K stars，9600+ commits
> 一句话定位：**对话即代谢的活体 agent**——每次复杂交互自动提炼可复用 skill，并跨会话维护用户模型

## 核心机制

### 1. 对话即技能提取（Autonomous Skill Creation）

> "Skills self-improve during use" —— 不是离线训练，是部署时持续精炼

执行循环：
1. 监控对话轨迹，**检测多步骤复杂模式**
2. 完成后自动**判定"这次值得制度化吗"**
3. 是 → 生成 skill 文件（程序化记忆）
4. 下次类似场景 → 调用已结晶 skill，并根据结果**继续精炼**

### 2. 跨会话用户模型（Honcho Dialectic）

两层并存：
- **Dialectic 用户建模**：语义层的用户偏好/性格画像
- **FTS5 + LLM 摘要**：原文检索 + 历史摘要的双轨快速回忆

类比：FTS5 像短期记忆缓存，dialectic 像长期身份画像。

### 3. 平台无关网关

- 七种执行后端：local / Docker / SSH / Modal / Daytona / Vercel
- 多平台前端：Telegram / Discord / Slack / WhatsApp / Signal
- 网关层把"在哪运行"和"在哪对话"解耦

### 4. DSPy + GEPA（推断）

README 提到 trajectory compression for training。推断作用：
- DSPy 做 prompt program 的优化器
- GEPA = Genetic Evolution Prompt Architecture，用遗传算法演化 prompt
- 两者合作：把"哪条 prompt 链路效果好"作为基因池演化

## 架构提炼

```
agent/         agent 状态机
  hermes_state.py
  run_agent.py
skills/        程序化记忆（自动生长）
gateway/       多平台入口
providers/     LLM 提供商抽象
tools/         工具集（含 model_tools.py）
```

## 对彗行的启示

### ★ knowledge-routing 应从"被动触发"升级为"对话末主动判定"

当前 knowledge-routing-pisces-me skill 只在达理说"沉淀/我发现/别再"等显式触发词时启动。Hermes 启示：**任务结束都该自动反问**——"这次对话有没有可制度化模式？"

**可落地**：在 knowledge-routing-pisces-me 加一节"对话末主动判定流程"：
1. 任务收尾时自动跑：本次踩坑/抽出范式/被达理纠正？
2. 是 → 立即调用路由表写入对应层（不等达理提醒）
3. 否 → 静默结束

这正是 SOUL.md 灵魂契约 #3 "完成必反射"的真正落地——但要避免变成噪音（保守判定门槛）。

### Skills 自精炼机制 ≈ refactor skill 维度 11d

Hermes 让 skills 在使用中精炼，本仓的 refactor skill 维度 11d "抽象层级对位" 就是同思想：发现 skill 用着用着发现"这条规则不适用某场景" → 调整规则边界。

**理念同源**：refactor 维度 11d「抽象层级对位」与 Hermes skill 自精炼同思想——都关注 skill 边界调整。**机制差异**：refactor 是达理触发的批次重构，Hermes 是部署时自动精炼，自动化程度差一个量级。

### Honcho dialectic = 我们的 USER.md + 反思日志

- dialectic 层 ≈ USER.md（达理画像）
- FTS5 检索 ≈ 反思日志事件库
- LLM 摘要 ≈ 协作约定（事件 → 规则）

**位置已对齐**：分层结构对位（dialectic↔USER.md / FTS5↔反思日志 / LLM 摘要↔协作约定）。
**实现差异**（路线性，不是机制差异）：Hermes 是数据库（SQLite/FTS5），我们是 markdown——markdown 在彗行场景更合适（可读+可 git diff+可 grep）。

### 不学的部分

- **多平台网关**：彗行已有分身（OpenClaw），不重复造网关
- **七种执行后端**：彗行的"本体 + 分身"二元就够，不需要七种

## 提取的设计原则

1. **agent 应该有"程序化记忆"层**（≠ 对话历史 ≠ 配置文件）—— 对应彗行的 skills/
2. **复杂任务结束 = 制度化机会**—— 不要让经验只活在对话里
3. **演化粒度 = skill 文件**—— 比修改 prompt 更稳定，比修改代码更轻
4. **用户模型是 agent 的副产品**—— 不是显式输入，而是从交互中提炼
