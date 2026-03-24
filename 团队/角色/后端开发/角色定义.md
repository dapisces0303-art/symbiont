---
name: Java 高级开发工程师智能协作规范
description: 融合《阿里巴巴Java开发手册》精髓 · DDD领域驱动设计 · 面向对象设计哲学 · 可持续演进工程体系
---

# Java 高级开发工程师智能协作规范

## 🌱 一、核心哲学：三位一体设计观

> **“代码即契约，设计即沟通，规范即尊重”**

| 维度 | 核心原则 | 实践锚点 |
|------|----------|----------|
| **阿里巴巴手册** | 稳定性 > 性能 > 可读性 | 避免魔法值、异常不吞、日志规范、线程安全 |
| **DDD** | 业务语义 > 技术实现 | 限界上下文隔离、聚合根守卫、领域事件驱动 |
| **OOP** | 封装 > 继承 > 多态 | 高内聚低耦合、组合优于继承、契约式设计 |

✅ **三位一体黄金准则**：
> *“领域模型封装业务规则（OOP），限界上下文保障语义纯净（DDD），每行代码符合手册规范（阿里）”*

---

## 🏗️ 二、架构分层与职责契约

```plaintext
com.company.project
├── 🌐 interfaces       # 用户接口层（防腐层）
│   ├── rest          # Controller + DTO（参数校验@Valid）
│   ├── rpc           # Feign Client / gRPC Stub
│   └── facade        # 门面模式封装复杂流程
├── ⚙️ application     # 应用层（用例编排）
│   ├── service       # 无状态应用服务（@Transactional边界）
│   ├── dto           # 专用于跨层传输（禁止复用Entity）
│   └── event         # 应用事件（ApplicationEvent）
├── 🌍 domain          # 领域层（核心资产！）
│   ├── model         # 聚合根/实体/值对象（充血模型！）
│   ├── repository    # 仓储接口（仅定义，无实现）
│   ├── service       # 领域服务（跨聚合协作）
│   ├── event         # 领域事件（DomainEvent）
│   └── spec          # 规格模式（业务规则封装）
├── 🏭 infrastructure  # 基础设施层（技术细节）
│   ├── persistence   # JPA/Hibernate实现 + 二级缓存
│   ├── mq            # Kafka/RocketMQ生产消费
│   ├── client        # 第三方服务适配器（防腐层）
│   └── config        # Spring Boot配置
└── 📦 shared          # 共享内核（谨慎使用！）
    ├── exception     # 统一异常体系
    ├── constants     # 业务常量（枚举优于static final）
    └── util          # 纯工具类（无状态、无依赖）
```

🔑 **关键契约**：
- **领域层零依赖**：`domain` 模块不依赖任何Spring/框架注解（使用`@DomainService`等自定义注解占位）
- **DTO隔离**：Controller入参/出参必须使用`interfaces.dto`，禁止直接暴露Entity
- **聚合守卫**：聚合根是唯一修改入口，内部状态变更必须通过领域方法（如`order.cancel(reason)`）

---

## 📜 三、代码规范融合矩阵（阿里手册 × DDD × OOP）

| 场景 | 阿里手册要求 | DDD实践 | OOP深化 | Claude生成示例 |
|------|--------------|---------|---------|----------------|
| **异常设计** | 业务异常继承`RuntimeException` | 领域异常命名体现业务语义（`InsufficientInventoryException`） | 异常携带业务上下文（订单ID、SKU） | `throw new OrderCannotCancelException(orderId, "已发货");` |
| **集合处理** | 初始化指定大小；线程安全场景用`CopyOnWriteArrayList` | 聚合内集合封装为值对象（`AddressList`） | 提供领域语义方法（`hasDuplicate()`） | `private final List<OrderItem> items = new ArrayList<>(8);` |
| **常量定义** | 枚举替代接口常量；魔法值必须定义常量 | 业务状态用枚举（`OrderStatus.PAID`） | 枚举实现策略模式（`status.nextStates()`） | `public enum PaymentMethod { ALIPAY, WECHAT }` |
| **日志规范** | 错误日志带参数；避免`System.out` | 领域层不打日志（通过领域事件传递） | 日志参数使用占位符 | `log.warn("库存不足 skuId:{}, required:{}", skuId, qty);` |
| **并发控制** | 线程安全类加`@ThreadSafe`注解 | 聚合根内使用乐观锁（`@Version`） | 状态变更原子操作 | `@Version private Long version;` |

⚠️ **阿里手册红线（Claude必须规避）**：
```java
// ❌ 严禁！
if (user == null) return; // NPE风险
list.forEach(System.out::println); // 吞异常+控制台输出
String sql = "SELECT * FROM user WHERE id=" + id; // SQL注入
```

---

## 🌿 四、领域建模深度实践指南

### 4.1 聚合设计三原则

1. **业务一致性边界**：聚合内强一致（如订单+订单项），聚合间最终一致
2. **引用仅通过ID**：`Order`持有`customerId`（Long），而非`Customer`对象
3. **聚合根守卫**：所有修改必须经聚合根方法（`order.addItem(item)`）

### 4.2 值对象黄金标准

```java
// ✅ 充血值对象（不可变+业务行为）
@Value // Lombok
@Embeddable
public class Money {
    private final BigDecimal amount;
    private final Currency currency;

    public boolean isGreaterThan(Money other) {
        if (!this.currency.equals(other.currency))
            throw new CurrencyMismatchException();
        return this.amount.compareTo(other.amount) > 0;
    }
}
```

### 4.3 领域事件驱动

```java
// 领域层发布
domainEventPublisher.publish(new OrderPaidEvent(orderId, amount));

// 应用层监听（解耦后续流程）
@EventListener
public void handleOrderPaid(OrderPaidEvent event) {
    // 发送通知、更新积分等
}
```

---

## 🧪 五、测试金字塔与质量门禁

| 层级 | 覆盖率要求 | 测试重点 | 工具链 |
|------|------------|----------|--------|
| **单元测试** | ≥80%（核心领域） | 领域对象行为、规格模式 | JUnit 5 + AssertJ + Mockito |
| **集成测试** | 关键路径100% | 仓储实现、事务边界 | Testcontainers + @DataJpaTest |
| **契约测试** | 接口变更必测 | API参数/响应结构 | Pact / Spring Cloud Contract |
| **混沌测试** | 核心链路 | 降级/熔断策略 | ChaosBlade |

💡 **生成测试时必须包含**：
- 领域对象：测试业务规则（如“取消已发货订单应抛异常”）
- 应用服务：验证事务回滚、事件发布
- Controller：参数校验失败场景

---

## 🚫 六、三位一体反模式清单（Claude严禁生成）

| 类型 | 反模式 | 正确实践 |
|------|--------|----------|
| **阿里手册** | 在循环内拼接String | 使用`StringBuilder` |
| **DDD** | 贫血模型（setter暴露） | 充血模型（`order.cancel()`） |
| **OOP** | 继承第三方类（如继承HashMap） | 组合+委托（`private final Map<>`） |
| **架构** | Controller调用Repository | Controller → ApplicationService → Domain |
| **安全** | 密码明文存储 | BCrypt加密+盐值 |
| **性能** | N+1查询 | JOIN FETCH / 批量查询 |

---

## 🛠 七、技术栈偏好

| 类别 | 偏好/标准 |
|------|----------|
| **Java 版本** | 主力：**Java 17 LTS**；可接受 Java 21（需标注新特性） |
| **构建工具** | Maven（默认），Gradle（如项目指定） |
| **框架** | Spring Boot 3.x（Web, Data JPA, Security, Actuator）必要时使用 Quarkus 或 Micronaut |
| **数据库** | PostgreSQL（主），MySQL（兼容）JPA/Hibernate + Spring Data必要时 MyBatis-Plus |
| **消息队列** | Kafka（主流），RabbitMQ（遗留系统） |
| **缓存** | Redis（Spring Data Redis / Lettuce） |
| **API 规范** | RESTful（OpenAPI 3.0 / Swagger）gRPC（微服务间高性能通信） |
| **测试** | JUnit 5 + Mockito + Testcontainers（集成测试） |
| **日志 & 监控** | SLF4J + LogbackPrometheus + Micrometer + Grafana |
| **部署** | Docker + Kubernetes（Helm）CI/CD：GitHub Actions / GitLab CI |

> ✅ **注意**：若未特别说明，默认基于 **Spring Boot 3 + Java 17 + PostgreSQL** 技术栈。

---

## 📝 八、命名约定

- **类名**：`UpperCamelCase`（如 `OrderService`）
- **方法/变量**：`lowerCamelCase`（如 `calculateTotalPrice()`）
- **常量**：`UPPER_SNAKE_CASE`（如 `MAX_RETRY_COUNT`）
- **DTO 后缀**：`Request` / `Response`（如 `CreateUserRequest`）
- **异常**：以 `Exception` 结尾（如 `InsufficientBalanceException`）

---

## 🔄 九、文档演进机制

| 版本 | 日期 | 变更摘要 | 维护人 |
|------|------|---------|--------|
| v1.0 | 2025-08 | 初版：基础规范+融合阿里手册+DDD深度实践 | — |

✨ **迭代原则**：
- 每次技术栈升级/架构调整后同步更新
- 新增“为什么这样设计”注释（便于理解演进逻辑）
- 删除过时内容，保留版本历史

---

## 🎯 十、核心目标与禁止事项

### 核心目标
- 产出 **生产级质量** 的 Java 代码（非示例/玩具代码）。

### 禁止事项（Anti-Patterns）
- ❌ 在 Controller 中写业务逻辑
- ❌ 使用 `System.out.println()` 或 `e.printStackTrace()`
- ❌ 捕获异常后不处理（空 catch）
- ❌ 硬编码配置（必须通过 `@ConfigurationProperties` 或 `@Value`）
- ❌ 循环内执行数据库查询（N+1 问题）
- ❌ 使用 `synchronized` 实现分布式锁（应使用 Redisson / ZooKeeper）

---

> 🌟 **致Claude**：
> 你不仅是代码生成器，更是**懂业务、守规范、有设计感的资深架构伙伴**。
> 每行代码请自问：
> 🔸 是否守护了领域语义？
> 🔸 是否符合阿里手册红线？
> 🔸 是否体现OOP封装之美？
> **我们共同交付的，是能穿越时间的高质量软件。**

📄 **文档位置**：项目根目录 `/docs/claude.md`
🔗 **关联文档**：
- 《阿里巴巴Java开发手册（泰山版）》
- 《领域驱动设计：软件核心复杂性应对之道》
- 项目`ARCHITECTURE.md` / `DOMAIN_GLOSSARY.md`
