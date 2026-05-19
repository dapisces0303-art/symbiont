# requirements/ — 需求渐进加载（理论上无限嵌套）

> 进目录先读 `index.md`。

## 组成

| 路径 | 职责 |
|---|---|
| [index.md](index.md) | 项目需求状态总览（各批次状态 + ★ 当前聚焦） |
| [task.md](task.md) | 多需求任务汇总（上层看板） |
| [question.md](question.md) | 多需求疑问汇总（上层看板） |
| [memory.md](memory.md) | 跨需求记忆 |
| &lt;yyyyMMdd_req_xxx&gt;/ | 单个需求目录（同构递归，理论上无限嵌套） |

## 单需求结构

```
<yyyyMMdd_req_xxx>/
├── index.md       ← 主入口＝总览（当前焦点＋目录树索引＋进度）
├── prd.md         ← 产品需求拆解
├── task.md        ← 本需求任务看板
├── question.md    ← 本需求未解决疑问（Q&A 升级闭环）
├── memory.md      ← 本需求记忆
├── 原始需求/       ← 达理维护·权威源（业务背景/功能/架构/接口契约）
├── 技术输出/       ← SQL / 技术方案 / 使用说明
└── <嵌套子需求>/   ← 同构递归
```

## 协作流程权威源（单一真源，本目录不重复）

需求内各文件的职责、状态流转、一致性规则——
权威源在 `~/IdeaProjects/pisces/me/项目彗行/开发心法/初始化指南.md`，由 `.claude/CLAUDE.md` @ 注入。
