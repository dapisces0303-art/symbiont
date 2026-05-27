# SimpleMem / EvolveMem · aiming-lab 精读

> 仓库：https://github.com/aiming-lab/SimpleMem
> 关键数据：LoCoMo +25.7% / 推理 token 降 ~30x / SOTA on LoCoMo + Mem-Gallery
> 一句话定位：**让检索基础设施自己演化**——不只是存内容，更让"怎么检索"持续优化

## 核心机制

### 1. EvolveMem 闭环（Evaluate→Diagnose→Propose→Guard）

```
[开发集 benchmark]
   ↓
[Evaluate] 测当前配置准确率
   ↓
[Diagnose] LLM 分析每个失败的根因
   ↓
[Propose] LLM 提议具体配置改变（top_k / 融合模式 / 反思轮数 ...）
   ↓
[Guard] 自动回滚（性能降则撤）+ 探索激励（避免局部最优）
   ↓
[新配置]   ←─循环─┐
   ↓             │
[Evaluate] ──────┘
```

### 2. AutoResearch 管道

约 50 个实验自动跑，无人工干预：
- 自动诊断失败模式 + 数据管道 bug
- 提议架构改进（不只是超参数）
- LLM 驱动的闭环迭代

### 3. 语义无损压缩（三阶段）

- 结构化压缩 → 在线合成 → 意图感知检索
- 配合多模态统一框架（文本/图像/音频/视频）

### 4. simplemem 包入口（设计哲学）

```python
sm = simplemem()         # mode="auto"
sm.add_dialogue(...)     # 自动路由到文本后端
sm.add_image(...)        # 自动路由到多模态后端
sm.optimize()            # 调 EvolveMem 演化循环
```

**一致心智模型**：无损压缩 → 意图检索 → 自我改进，三步走。

## 对彗行的启示

### ★ 巡检机制应升级为 Propose-Guard 闭环（最重要落地点）

当前 [harness-self-check skill](../../.claude/skills/harness-self-check/SKILL.md) 是**检测→报告**两步：
- ✅ 检测死链 / 契约破损 / 废弃术语 / 文件超期
- ✅ 出 markdown 报告
- ❌ 不提议修复方案
- ❌ 不评估改动前后效果

EvolveMem 启示：升级为 **Evaluate→Diagnose→Propose→Guard** 四步：

| 步骤 | 当前 | 升级目标 |
|---|---|---|
| Evaluate | scan.py 跑扫描 | 跑扫描 + 计算 QUALITY_SCORE |
| Diagnose | 列出问题 | 列出问题 + LLM 分析每个问题根因 |
| Propose | （缺） | 对 🟠 级问题给出修复建议（不自动执行） |
| Guard | （缺） | 应用前跑 QUALITY_SCORE 预估，下降则不应用 |

**保守原则**：所有 Propose 都需达理审，不自动执行——延续协作约定 #1 加强版。

### ★ AutoResearch 不直接学，但思想可借鉴

aiming-lab 让 LLM **自动跑 50 个实验**做架构研究。彗行不可能这么烧 token，但思想可借鉴：

- 长程任务的"阶段三汇总"环节，可让 reviewer agent 跑**多角度自动审视**（多 prompt 视角），而不是单次评估
- 类似 DGM 的 archive，多视角评估能避免单评估器盲区

### 探索激励 ≈ 避免协作约定固化

EvolveMem Guard 不只是"回滚错的"，还会**激励探索**（避免陷入局部最优）。

对彗行的对应：协作约定 14 条不该是"金科玉律"——应该定期反问"这条约定是不是已经被新场景证伪了"。重构 skill 维度 1 "最优架构倒推 + 空杯心态" 已经在做这件事。

**理念同源**（避免局部最优）：refactor 维度 1「最优架构倒推 + 空杯心态」与 EvolveMem Guard 探索激励同向。**机制差异**：refactor 是达理手工触发的批次重构，EvolveMem 是检索回路里的自动激励——量级差一个层级。

### 多模态统一框架 = 彗行未来方向

SimpleMem 用统一包接所有模态（文本/图像/音频/视频）。彗行目前是文本为主（markdown），将来如果加入视觉（screenshots / 图表）/ 音频（对话录音），可以参考这种统一接口设计。

**远期方向**：暂不动。

### 与 MemOS 的差异

| 维度 | MemOS | SimpleMem/EvolveMem |
|---|---|---|
| 演化对象 | 记忆内容（L1→L4 晋升） | 检索策略（top_k / 融合模式 / 等） |
| 评估机制 | 反馈驱动 | 开发集 benchmark + LLM 诊断 |
| 关注点 | 怎么存 + 怎么晋升 | 怎么检索 + 怎么调参 |

互补关系：MemOS 管"记忆体本身"，EvolveMem 管"取出方式"。彗行可同时借鉴。

## 提取的设计原则

1. **闭环必须有四步**（Evaluate / Diagnose / Propose / Guard）—— 缺一不可
2. **Guard 是安全阀**——没有回滚机制的自演化是灾难
3. **探索激励 vs 局部最优**——稳定的系统也需要主动质疑
4. **AutoResearch = LLM 替代研究员**——但需要客观评估器配合
5. **一致心智模型** 比 "多种接口"更重要——simplemem 单一入口的设计哲学
