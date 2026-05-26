# Anthropic · 多 Agent 协作 Harness 设计

> 原文：[anthropic.com/engineering/harness-design-long-running-apps](https://www.anthropic.com/engineering/harness-design-long-running-apps)
> 一句话：长程应用开发面对两个根本问题——**context 焦虑** 和 **自我评估偏差**；用 **Context Reset** + **GAN 启发的多 agent 架构（Planner/Generator/Evaluator）** 解决。

## 一、两大根本问题

### 问题 A：Context Window 填满导致 coherence 丧失

- 长任务中模型出现 **"context anxiety"**（情境焦虑）
- 接近其认知的 context 上限时，模型倾向**提前结束工作**
- Compaction（原位置压缩早期对话）**保留 continuity 但 context anxiety 仍存在**

→ 解决方案：**Context Reset**（清空整个 context，用 structured handoff 把状态交给下个 agent）

> 原话短引：Context resets are a key unlock

### 问题 B：自我评估偏差

- 让 agent 评估自己产出 → 倾向**自信地夸自己**
- 主观任务（如设计）最明显
- 即使产出明显一般，agent 也会说"挺好"

→ 解决方案：**Generator 与 Evaluator 分离**

## 二、Context Reset vs Compaction

| 维度 | Compaction | Context Reset |
|---|---|---|
| 定义 | 原位置总结早期对话 | 清空 context + structured handoff |
| Continuity | ✓ 保留 | ✗ 断裂 |
| Context Anxiety | ✗ 仍存在 | ✓ 消除 |
| Token 开销 | 低 | 高（需 handoff artifact） |
| Latency | 低 | 高（新 session） |
| Sonnet 4.5 下有效性 | 不足 | 必需 |
| Opus 4.6 下需求 | 可优化 | 可能不必需 |

> 原话短引：reset 提供 clean slate，代价是 handoff 工件要够完整

## 三、GAN 启发的 Generator-Evaluator 模式

```
Generator (生成者)  ←→  Evaluator (评估者)
       ↓                       ↓
   创建工作产出           主动测试/审查
       ↑ 接收具体反馈 ↑
```

关键发现：

- **将主观判断转化为可量化标准是突破口**
- Evaluator 用真实工具（Playwright）主动交互，**不是静态评分**
- 多轮迭代质量显著提升
- 经典 GAN 哲学：让"生成"和"判别"是独立模型/独立 prompt

## 四、前端设计案例：四个可量化标准

`Generator` 和 `Evaluator` 共享一套打分维度：

| 标准 | 定义 | 权重 |
|---|---|---|
| **Design Quality** | 设计作为整体的 cohesion（不是零散部分组合） | 高 |
| **Originality** | 证据显示有定制决策，不是模板/库默认 | 高 |
| **Craft** | 技术执行：排版 / 间距 / 色彩 / 对比度 | 低 |
| **Functionality** | 可用性 + 任务完成 | 低 |

为什么前两项权重更高？**Claude 在后两项默认就表现良好；前两项才是真正难的**。

实践细节：

- 用具体例子（few-shot）校准 Evaluator 判断
- Evaluator 通过 Playwright 实时与页面交互、截图、研究再评分

一个有意思的现象：某次迭代系统**意外从一个方向完全转向**——生成了 CSS 3D 透视的美术馆空间体验（原本预期平面布局）。这种"创意飞跃"是单轮生成难以达到的。

## 五、全栈应用：三 agent 架构

### Planner（规划者）

- **输入**：1-4 句简单用户需求
- **输出**：完整产品规格书（示例：16 个特性 / 10 个 sprint）
- **指示**：
  - 在范围上保持雄心勃勃
  - 关注产品 context 和高层技术设计，**避免过度指定细节**
  - 识别机会把 AI 功能融入规格

**原理**：Planner 过度指定细节会把错误级联到下游。

### Generator（生成者）

- **技术栈**：React + Vite + FastAPI + SQLite/PostgreSQL
- **工作模式**：Sprint 制，每轮实现一个特性
- **职责**：
  - 与 Evaluator 协商 **Sprint Contract**（定义"完成"标准）
  - 实现代码（带 git 版本控制）
  - Sprint 结束自我评估

**Sprint Contract** 是核心机制：编码前 Generator 提议"将构建什么 + 如何验证"，Evaluator 审查以确保构建的是正确的东西。**目的：缩小 spec 和可测试实现之间的鸿沟**。

### Evaluator（评估者）

- **工具**：Playwright MCP（实际点击和测试应用）
- **流程**：像真实用户一样遍历应用，测试 UI / API / 数据库状态
- **评分标准**：改编自前端 4 维度，适配产品深度/功能性/视觉/代码质量
- **判定**：任何标准低于阈值则 sprint 失败，反馈给 Generator

**关键发现**：

> 原话短引：开箱即用的 Claude 是差劲的 QA

- 会识别问题但自说自话决定"不是大问题"
- 需要多轮 tuning 循环才建立可靠评估
- 即使如此，仍有 headroom：布局细节、直觉交互、深层 bug

## 六、Solo vs Full Harness 的数字对比

### Retro Game Maker（视频游戏制作工具）

| 指标 | Solo 单 Agent | Full Harness |
|---|---|---|
| 时长 | 20 分钟 | 6 小时 |
| 成本 | $9 | $200 |
| 倍率 | 1 | 20× 贵 |

Solo 问题：

- 布局浪费空间
- 工作流刚性、无 UI 引导
- **核心功能破损**：entity 不响应输入；entity 定义和游戏运行时接线断裂

Harness 成果：

- 界面美观一致、使用全 viewport
- 更丰富的 sprite 编辑器
- 内置 Claude 集成（用户能用 prompt 生成游戏部分）
- 可实际游玩（虽有边界碰撞 bug）

### Digital Audio Workstation（更新的 Opus 4.6 版本，移除 sprint 结构）

| 阶段 | 时长 | 成本 |
|---|---|---|
| Planner | 4.7 min | $0.46 |
| Build Round 1 | 2h 7min | $71.08 |
| QA Round 1 | 8.8 min | $3.24 |
| Build Round 2 | 1h 2min | $36.89 |
| QA Round 2 | 6.8 min | $3.09 |
| Build Round 3 | 10.9 min | $5.88 |
| QA Round 3 | 9.6 min | $4.06 |
| **总计** | **3h 50min** | **$124.70** |

### QA 发现的真实缺陷示例

| 合同标准 | Evaluator 发现 |
|---|---|
| Rectangle fill tool | **失败**：工具仅在拖动起/终点放置 tiles，未填充区域。`fillRectangle` 存在但 mouseUp 时未触发 |
| 选择/删除 entity 生成点 | **失败**：Delete handler 要求 `selection` 和 `selectedEntityId` 都设置，但点击 entity 只设后者 |
| 通过 API 重新排序动画帧 | **失败**：`PUT /frames/reorder` 路由定义在 `/{frame_id}` 之后；FastAPI 把 'reorder' 匹配为 frame_id 整数，返回 422 |

——**这些是 unit test 抓不到的、真实运行才能发现的 bug**。

## 七、关键哲学引言

1. **Harness 中每个组件都编码了一个关于"模型不能独立完成什么"的假设，这些假设值得压力测试**
2. **随模型改进，围绕模型的脚手架重要性会随时间减少**——但
3. **有趣的 harness 组合空间不会因模型改进而缩小，而是转移**
4. **把"做工作的 agent"和"评判工作的 agent"分离，是解决自我评估偏差的强大杠杆**

## 八、Do / Don't

### ✅ Do

- **实验并读 agent 的 traces**——观察其行为再调
- **文件通信替代直接对话**——一个 agent 写文件，另一个读文件回应
- **分离生成与评估**——可调试性远高于自我批评
- **根据模型能力重新审视 harness**——新模型出来后剥离不再 load-bearing 的组件
- **用实际工具交互**——Evaluator 用 Playwright 主动点测
- **定义明确 Sprint Contracts**——编码前先达成协议

### ❌ Don't

- 让 Generator 自评——系统偏差
- 仅依赖 compaction 处理 context 问题
- 过度指定实现细节（Planner 层面）
- 假设 harness 需求不变——持续 stress test

## 九、未来方向

- 不存在"最终的"harness——需持续迭代和压力测试
- 模型改进**改变了边界**：以前需要 harness 支撑的能力，新模型可能自己处理
- 反过来，更强模型**开启新的 harness 可能性**：更复杂的多 agent 编排变得可行

> 原话精神：AI 工程师的工作就是不断寻找下一个新的组合

## 十、关键术语对照

| 术语 | 含义 |
|---|---|
| Harness | 围绕模型的脚手架/编排系统 |
| Generator / Evaluator / Planner | 分别负责生成/评估/规划的 agent 角色 |
| Context Anxiety | 模型接近 context 上限时提前结束的倾向 |
| Context Reset vs Compaction | 两种长 context 管理策略 |
| Sprint Contract | Generator 和 Evaluator 在编码前的协议 |
| Self-Evaluation Bias | agent 自评时的过度肯定 |
| Load-bearing Component | harness 中真正承担性能的组件 |
| Structured Handoff | 跨 agent / session 的结构化状态传递 |
| Few-shot Examples | 用具体例子校准模型行为 |

## 对本仓的具体启示

| Anthropic 做法 | 本仓对应位置 / 现状 | 是否值得引入 |
|---|---|---|
| Context Reset > Compaction | 本体长程自主迭代尚未明确"主动 reset" | 🟢 可明确：长任务什么时机让对话结束 + 留 handoff 文件 |
| Generator + Evaluator 分离 | 用户级 `reviewer` agent 已存在 | ✅ 工具已就位；需在反思自检流程中**显式调度** |
| Planner / Generator / Evaluator 三角 | 本体 AI 团队的 7 角色已分工 | 🟢 可对位检查：哪些场景该用三 agent 流而非单 agent |
| Sprint Contract（编码前先约定通过标准） | 本体重构契约的 12 维清单类似 | 🟢 可借鉴——重大任务前先输出"完成定义" |
| 评估维度：design quality / originality / craft / functionality | 本仓审美偏好定性 | 🟡 文档类工作可类比定义维度 |
| 用 Playwright 真实交互测试 | 已有 claude-in-chrome MCP | ✅ 工具已就位 |
| "随模型升级剥离非 load-bearing 组件" | 协作约定 / skill 系统会不会随模型升级冗余化？ | 🟢 重要 meta 视角——每次模型升级后应主动审视 harness |
| 多轮 tuning 才能让 Evaluator 可靠 | 反思日志 / 协作约定迭代承担 | ✅ 节奏已对齐 |
