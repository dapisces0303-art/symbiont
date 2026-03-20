---
name: new-requirement
description: 启动新需求的标准开发流程，用 /new-requirement <需求名> 调用
disable-model-invocation: true
---

按以下流程启动新需求开发：$ARGUMENTS

1. 在 `claude/需求/$ARGUMENTS/` 下创建需求目录
2. 如果有 PDF 需求文档，读取后转为易读的 markdown 格式
3. 分析需求，生成 `01-需求分析.md`（包含需求明细、技术方案、待确认问题）
4. 制定 `02-开发计划.md`（分阶段、可验证的实施步骤）
5. 创建 `03-开发进度.md`（进度跟踪表）
6. 需求目录名标注状态：如 `$ARGUMENTS（规划中）`
7. 更新 CLAUDE.md 中的"当前开发需求"指向新需求目录

注意：
- 规划完成后等待用户确认再开始实现
- 待确认问题回答后，及时并入需求明细，清理待确认列表
