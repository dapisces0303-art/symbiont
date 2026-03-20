---
name: commit
description: Git提交规范，执行git commit时自动应用
---

# Git 提交规范

## Commit message 格式
```
<type>: <subject>
```

## type 类别
- `feat`：新功能（feature）
- `fix`：修补 bug
- `refactor`：重构（非新增功能，非修改 bug 的代码变动）
- `test`：增加测试
- `docs`：文档（documentation）
- `chore`：pom 文件、配置文件、通用辅助工具类的变动

## subject 规则
- commit 目的的简短描述
- 不超过 50 个字符
- 结尾不加句号

## 示例
```
feat: 添加ai润色功能
fix: 修复并发执行覆盖数据的问题
refactor: 移除废弃功能代码
```
