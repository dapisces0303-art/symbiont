# .ai/ — AI 协作接口层（工具无关 · 权威源）

> 本目录工具无关：换 Claude Code 为 `.cursor/` `.opencode/` 时本目录不动，只换实现层 wrapper。
> 进目录先读本 index.md。

## 组成

| 路径 | 职责 |
|---|---|
| [工作流程.md](工作流程.md) | 彗行在项目里的工作流程（稳定，对所有项目适用，引用 requirements/index.md） |
| [项目规范与约定/](项目规范与约定/) | 框架版本 / JDK / DB / MQ / 模块命名 / 业务规范（权威源 → 内化到 .claude/） |
| [requirements/](requirements/) | 需求渐进加载（理论上无限嵌套） |
| [toSelf/](toSelf/) | 向本体反哺认知的三态目录 |

## 项目规范与约定 ↔ .claude/ 关系

**项目规范与约定/ 是权威源**：先在此维护好项目规范，再由彗行内化到 `.claude/`（claude.md / skills / rules / memory）。

## 协作流程权威源（单一真源，本目录不重复）

requirements/ 内各文件的职责、状态流转、一致性规则——
权威源在 `~/IdeaProjects/pisces/me/项目彗行/开发心法/初始化指南.md`，由 `.claude/CLAUDE.md` @ 注入。
