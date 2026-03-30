---
paths: "**/*.java"
---

# Java 编码规范（基于阿里巴巴Java开发手册）

编辑 Java 文件时严格遵守以下规范。

## 命名

- 类名：UpperCamelCase（`UserService`，不是 `user_service`）
- 方法/变量：lowerCamelCase（`getUserById`，不是 `GetUserById`）
- 常量：全大写下划线（`MAX_RETRY_COUNT`）
- 抽象类以 `Abstract` 开头；异常类以 `Exception` 结尾；测试类以 `Test` 结尾
- 布尔变量不加 `is` 前缀（`deleted`，不是 `isDeleted`），POJO getter 同理
- 包名全小写，单数形式（`com.example.service`，不是 `services`）

## 异常处理

- 不吞异常：catch 后必须记录日志或向上抛出，不能空 catch
- 不用异常控制业务流程（不用 try-catch 做条件判断）
- 对外接口必须捕获异常，内部实现优先使用 unchecked exception
- finally 块不能有 return 语句
- 自定义异常继承 RuntimeException，提供带 message 和 cause 的构造器

## 日志

- 使用 SLF4J + `{}` 占位符，禁止字符串拼接（`log.info("user={}", user)`）
- 禁止在循环体内打 info 级别日志
- 生产代码不留 `System.out.println`
- 异常日志必须含堆栈：`log.error("msg", e)`，不是 `log.error(e.getMessage())`

## 集合

- 返回空集合用 `Collections.emptyList()`，不返回 null
- 初始化 ArrayList/HashMap 时指定初始容量（避免频繁扩容）
- 使用 entrySet() 遍历 Map，不用 keySet() 再 get()
- 不在 foreach 循环里用 remove/add，用 Iterator 或 removeIf

## OOP

- 方法单一职责：一个方法只做一件事，超过 80 行考虑拆分
- 类的成员变量必须有访问控制符，不暴露 public 字段
- 覆写方法加 `@Override`
- 静态方法不能被覆写，不要用实例调用静态方法
- POJO 类必须覆写 `toString()`，便于日志排查

## 并发

- 线程/线程池必须命名（`new ThreadFactoryBuilder().setNameFormat("xxx-%d")`）
- 共享变量访问必须同步，优先用 `java.util.concurrent` 包
- 不在高并发场景用 HashMap（用 ConcurrentHashMap）
- `SimpleDateFormat` 非线程安全，不能作为静态共享变量

## 其他

- 长整型字面量加 `L`（`10000L`，不是 `10000`）
- 浮点数比较用 `BigDecimal`，不用 `==`
- 魔法值必须定义为常量，禁止直接使用
- 不允许出现未使用的 import 和变量
