# Darwin-Gödel Machine · 精读

> 论文：https://arxiv.org/abs/2505.22954
> 作者：UBC / Vector Institute / NYU / Edinburgh / Meta Superintelligence Labs
> 一句话定位：**agent 改写自己代码**——SWE-bench 20% → 50%，Polyglot 14.2% → 30.7%
> 思想源头：Schmidhuber 2003 Gödel Machine（理论）+ Darwinian 进化（开放探索）

## 核心机制

### 1. 自我修改循环

```
[Foundation Model]
   ↓ 生成
[Agent v_n]   ←──存档──┐
   ↓ 跑                │
[Coding Benchmark]      │ 加入 archive
   ↓ 评分               │
[Improved Agent v_n+1] ─┘
```

agent 不只是 prompt 调用模型——它**修改自己的源码**：
- 修改 code editing tool 实现
- 修改 long-context 管理策略
- 修改 peer-review 机制
- 修改任何可被 LLM 修改的组件

### 2. 客观评估（Coding Benchmark）

关键：**不允许自我吹嘘** —— 用 SWE-bench / Polyglot 等真实编码任务作为客观评估器。性能涨了才算改进，没涨就回退到 archive。

### 3. Archive + Sample + Mutate（达尔文式开放探索）

不是单线优化（容易困在局部最优），而是：
- **Archive 保留所有变种**（包括"表面看似无用"的）
- 每轮**采样一个 agent**（不一定是最优的，鼓励多样性）
- **变异生成新版**
- 评估 + 入档

这是开放式探索（Open-Ended Evolution）的核心——**新颖性 + 性能**双驱。

### 4. 为什么"自我修改 + 客观评估"是关键

Schmidhuber 原 Gödel Machine 要求"可证明的改进"——理论完美但实操不可能。DGM 用经验证据替代证明：**跑得动就行**。

这是从"理论保证"到"工程可行"的关键妥协。

## 对彗行的启示

### ★ 演进.md § 五 长程自主迭代 = 彗行的 DGM（最重大发现）

DGM 三件套 → 彗行三件套：

| DGM | 彗行对应 |
|---|---|
| Archive | git log + [接力棒文件](../../本体协作框架/重构/渐进重构机制.md) + 反思日志 |
| Mutate | refactor skill / 协作约定升级 / SOUL 调整 |
| Evaluate | [巡检](../../本体协作框架/巡检/index.md) + [QUALITY_SCORE](../../本体协作框架/QUALITY_SCORE.md) + [reviewer agent](../../.claude/agents/reviewer.md) |

**结构已对齐**（人工驱动）：archive / mutate / evaluate 三件套结构存在。
**关键机制差异**：DGM 是 agent 自动决断+自动循环；彗行是**彗行提议 + 达理决断**（保守策略 · 协作约定 #1 加强版），evaluate 是 QUALITY_SCORE 月度人工而非每次循环。位置对位 ≠ 机制对位。

### ★ 客观评估机制需要加强（QUALITY_SCORE 升级）

DGM 用 SWE-bench 作为客观尺度。彗行目前的 QUALITY_SCORE 是月度人工评分（8 支柱成熟度）。

**可深化**：
- 把 QUALITY_SCORE 从"月度人工"升级为"每次代谢循环自动"
- 增加可量化指标：死链数 / 废弃术语数 / 文件超期数 / skill 使用频率 / 反思日志事件数
- 改动后**自动跑前后对比**，评分下降则回滚（呼应 EvolveMem Guard）

### Archive 应保留失败的变种（被忽视的点）

DGM 的关键洞察：**保留"看似无用"的变种**——开放探索需要多样性。

**彗行对应缺口**：当前 git log 只保留"被采纳"的演化，**被达理否决的提案**没有专门归档（顶多在对话中提过就消失了）。

**可落地**：建 `本体协作框架/演进/被否决的提案.md`（或类似），保留"为什么没采纳"，供未来场景变化时翻看。这是 DGM Archive 的轻量版。

### 不学的部分

- **AI 真改自己代码**：DGM 是研究系统，agent 改自己的 Python 源码。彗行目前不需要走到这一步——SOUL/协作约定/skill 这些**认知层文件**就是彗行的"代码"，改它们已经够用。
- **完全自动化**：DGM 全自动循环。彗行保留达理审批——这是有意为之的保守策略。

### harness 减重的实证（呼应协作约定 #14）

DGM 证明：当 agent 强到能改自己时，**外层 harness 必然内化**——agent 的工具、prompt、memory 管理都成了可演化对象。

**对彗行的指引**：harness 是过渡工程的判断是对的。长期看，越来越多 harness 部件会从工具层（`.claude/`）下沉到认知层（SOUL/USER/经验沉淀）直接生效。每次代谢循环主动审视"这个 harness 部件还需要吗"。

## 提取的设计原则

1. **没有客观评估的自我改进是自我吹嘘**——必须有外部尺度
2. **Archive 保留所有变种**——多样性是开放探索的燃料
3. **理论保证 vs 工程可行**——选可行的（跑得动就行）
4. **mutate 粒度可大可小**——从改 prompt 到改代码都可以
5. **harness 自身可被演化**——这是 agent 进化的终极形态

## 关联资源

- 论文 PDF：https://arxiv.org/pdf/2505.22954
- OpenReview 讨论：https://openreview.net/forum?id=pUpzQZTvGY
- MarkTechPost 解读：https://www.marktechpost.com/2025/06/06/darwin-godel-machine-...
