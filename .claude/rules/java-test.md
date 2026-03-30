---
paths: "**/*Test.java, **/*Tests.java"
---

# Java 测试规范

## 结构

- 测试方法命名：`should_<期望结果>_when_<条件>`（如 `should_return_empty_when_user_not_found`）
- 每个测试方法只验证一个行为
- 使用 AAA 结构：Arrange（准备）/ Act（执行）/ Assert（断言）

## 断言

- 优先用 AssertJ（`assertThat(result).isEqualTo(expected)`），可读性强
- 断言要有意义：不要只断言 `assertNotNull`，要验证具体值
- 异常测试用 `assertThrows`，不用 try-catch

## 覆盖范围

- 核心业务逻辑必须覆盖：正常路径 + 边界值 + 异常路径
- 不测试 getter/setter、toString 等纯模板代码
- Mock 只用于隔离外部依赖（数据库、HTTP），不 Mock 被测类本身
