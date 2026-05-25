# 协作机制

> 教项目彗行**怎么用 [`../项目上下文/`](../项目上下文/) 那套上下文，跨会话把活干顺**。
> 稳定，对所有项目适用。Claude Code 已内置的能力不重复，只写项目协作特有的法度。

## 组成

| 文件 | 职责 |
|---|---|
| [`入驻契约.md`](入驻契约.md) | **认知层**：彗行入驻业务项目的领域特化（被用户级 [`onboarding-pisces-me` skill](~/.claude/skills/onboarding-pisces-me/SKILL.md) 引用 · 通用方法论在基类 [`onboarding` skill](~/.claude/skills/onboarding/SKILL.md)） |
| [`沉淀契约.md`](沉淀契约.md) | **认知层**：彗行 8 行全景路由表（被用户级 [`knowledge-routing-pisces-me` skill](~/.claude/skills/knowledge-routing-pisces-me/SKILL.md) 引用 · 通用方法论在基类 [`knowledge-routing` skill](~/.claude/skills/knowledge-routing/SKILL.md)） |
| [`工作流程.md`](工作流程.md) | 开工→读进展→报告→自动干活→收工→记录→下次无缝衔接 + 首次会话起手式 |
| [`任务与一致性.md`](任务与一致性.md) | 任务状态流转 + 完成定义 + 实时一致铁律 + 同步矩阵 + 疑问升级路径 |
| [`沉淀回流.md`](沉淀回流.md) | toSelf/ 三态目录反哺本体 + 知识归属 + 沉淀触发契约 |

> **触发型契约的工具层**（按需触发，不污染常驻 context）由用户级 skill 系统承载——本目录的契约文件保留作**认知权威源**（工具无关）。skill 子类继承基类 + 引用本目录认知，AI 自动合并使用，套 [`~/.claude/rules/inheritance-by-convention.md`](~/.claude/rules/inheritance-by-convention.md) 分层继承约定。
