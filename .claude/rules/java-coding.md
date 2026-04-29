---
paths: "**/*.java"
---

# Java 编码规范（基于阿里巴巴Java开发手册）

编辑 Java 文件时严格遵守以下规范。

## 命名

- 抽象类以 `Abstract` 开头；异常类以 `Exception` 结尾；测试类以 `Test` 结尾
- 包名全小写，单数形式（`com.example.service`，不是 `services`）

## OOP

- 方法单一职责：一个方法只做一件事，超过 80 行考虑拆分

