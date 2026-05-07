---
paths: "**/*.java"
---

# 达理式 — MQ 消息编程模型

> 一层抽象让开发者**只写 4 件事**，不关心 MQ 底层。框架兜底序列化 / 事务边界 / 幂等 / 失败可观察 / Broker 适配。

## 设计目标

| 开发者写 | 框架兜底 |
|---|---|
| 定义 Mo（消息载体） | 序列化 / 反序列化 |
| 注解订阅（`@MQSubscriber`） | 监听器扫描 / 路由 |
| 一行发送（`mqSender.send`） | 事务/方法边界、broker 启动等待 |
| 业务幂等键 | msgId 幂等、失败补偿、钉钉告警 |

写代码时**禁止**：手动 try-catch broker 异常 / 手动判断 broker 是否启动 / 手动序列化 / 手动重试。这些都属于框架职责。

---

## 开发者层（你要做的 4 件事）

### 1. 定义消息载体（Mo）

```java
public class DevDataflowUpdatedMo extends DevBaseMo {
    private long currentUserId;
    private long dataflowId;

    public MQMsgUnit toMq() {
        return new MQMsgUnit(
            MQDevTopic.TOPIC_NAME,
            MQDevTopic.DATAFLOW_UPDATED,
            JSON.toJSONString(this),
            true   // transactional：业务方法/事务成功后才发
        );
    }
}
```

约定：
- 命名 `<模块><事件>Mo`（`DevFormDataChangeMo` / `UserLoginMo` / `BulletinCardCreatedMo`）
- 继承 `<模块>BaseMo`（通用字段：tenantId / 操作时间 / 操作人）
- 自带 `toMq()` 方法 → `MQMsgUnit`

### 2. 注解订阅

```java
@Component @MQSubscriber
public class DataflowFormDataOpMsgListener implements ReceiveCallback {
    @MQSubscriber(topic = MQDevTopic.TOPIC_NAME, tag = DATA_CREATED + "," + DATA_UPDATED)
    public boolean onFormDataChange(MqMsg mqMsg) {
        DevFormDataChangeMo mo = JsonKit.jsonDecode(mqMsg.getBody(), DevFormDataChangeMo.class);
        // 业务处理
        return true;
    }
}
```

约定：
- 类名 `<模块><事件>MsgListener`
- 一个类可有多个 `@MQSubscriber` 方法（多 tag 用逗号）
- 返回 `boolean`：业务表达成败，**框架决定**是否 ack（你不用判断 ConsumeResult）

### 3. 发送 — 一行

```java
mqSender.send(new DevDataflowUpdatedMo(userId, dataflowId).toMq());
```

约定：
- **就这一行**。不 try-catch、不等返回值、不判断 broker 状态
- 通常出现在 Service 5 步模板的第 ⑤ 步"协作"

### 4. 业务幂等键（你的责任）

框架保证 **msgId 维度幂等**，业务侧仍需保证 **业务键维度幂等**——同一个业务事件的多次重发都安全。

```java
@MQSubscriber(...)
public boolean onUserCreated(MqMsg mqMsg) {
    UserCreatedMo mo = JsonKit.jsonDecode(mqMsg.getBody(), UserCreatedMo.class);
    String key = "user::created::" + mo.getUserId();          // 业务键
    if (redisUtil.hasKey(key)) return true;                   // 业务幂等
    redisUtil.set(key, true, 3600);
    // ... 业务
    return true;
}
```

约定：
- Redis key 三段式 `<模块>::<场景>::<业务键>`
- 业务幂等周期按场景定（30s / 1h / 24h）
- 强一致场景用 DB 唯一索引（如订单号、流水号）替代 Redis

---

## 框架层（你不用关心的 5 件事）

### A. 序列化
Mo `toJSONString()` → 入消息体；消费端 `JsonKit.jsonDecode(body, Mo.class)`。fastjson 多态自动支持（见 [`达理式-Schema驱动.md`](达理式-Schema驱动.md)）。

### B. 事务/方法边界
事务消息（`transactional=true`）等业务"成功"才真正投递：
1. 优先：`@MethodLife` 标注的业务方法 → 方法尾发（智能助手等单线程链路）
2. 次之：Spring 事务激活 → `afterCommit()` 发
3. 兜底：当场发

### C. 消费幂等
`mq_message_consumer` 表唯一索引 `(consumerGroup, msgId)` —— 重复 msgId 框架直接拦截，不会调到业务 listener。

### D. 持久化与可观察

| 表 | 作用 |
|---|---|
| `mq_message` | 发送审计（success 标识、可手动 resend） |
| `mq_message_consumer` | 消费幂等控制 |
| `mq_message_consumer_item` | 每个 listener 调用记录、失败 errorMsg |

发送/消费异常 → 走单独 logger（如 `req-execute-error-event`）→ 钉钉告警通道。**失败不静默**。

### E. Broker 适配
默认 RocketMQ。`IMqProducer / IMqConsumer` 接口可替换为 Kafka / RabbitMQ。开关 `zgg.mq.proxy.enabled=true`，未启用时 `mqSender.send()` 直接 no-op（开发环境友好）。

---

## 契约

| 角色 | 保证 / 责任 |
|---|---|
| 框架 | 至少一次投递（at-least-once）、msgId 幂等、失败可观察、broker 启动等待 |
| 开发者 | 业务幂等键、listener 内部异常自处理或抛出、Mo 命名规范 |

---

## 已知坑（**借鉴本编程模型时必须修**）

ygg 现有实现仍在演进中，未来重写或新项目实现这套模型时需补：

1. **消费侧异常捕获过宽** — `catch (Exception)` 把 IO 抖动、Mongo 超时全当作"已消费"。改为只捕 `DuplicateKeyException`。
2. **`MqMessageConsumer.status` 状态机断流** — 创建后 `ing` 状态从未更新到 `success/fail`，`MqMessageService.consumer()` 缺 `mqMessageConsumerBiz.success/fail` 调用。
3. **发送失败无自动补偿** — `mq_message.success=false` 写表后无定时 job 重发。需加扫描重发 + 指数退避。
4. **`@MethodLife` ThreadLocal 跨线程失效** — 业务方法内 fork 异步线程再发消息时，监听器丢失。要么文档警告，要么换 `TransmittableThreadLocal`。
5. **DLQ 缺失** — 连续失败消息没有死信表/通道，仅靠钉钉告警人工处理。

修这些之前，**借鉴思路而非代码**。

---

## 新项目实现路径

### MVP — 最小可行实现

**3 张表**（DDL 骨架）：

```
mq_message             (id, producer, topic, tag, msgId, serialNumber, businessVal,
                        body, ordered, transacted, delay, deliverTime, success, createdTime)

mq_message_consumer    (id, consumerGroup, msgId, serialNumber, status, createdTime)
                       UNIQUE INDEX (consumerGroup, msgId)        -- 消费幂等关键

mq_message_consumer_item (id, consumerGroup, msgId, serialNumber, clazz, method,
                          successed, errorMsg, retryCount, tryTime,
                          consumerTimeMillis, createdTime)
```

**6 个核心类 + 1 注解 + 1 基类**：

| 组件 | 职责 |
|---|---|
| `MqSender`（业务入口） | 一行 `send(MQMsgUnit)`，仅转发 |
| `IMqMessageService` / `MqMessageService` | 编排：produce 决策（事务/方法边界）+ consumer 路由（幂等 + listener 调用） |
| `IMqProducer` / `MqProducerProxy` | Broker 适配 — 发送 |
| `IMqConsumer` / `MqConsumerProxy` | Broker 适配 — 订阅 |
| `MqContext` | listener 注册表（启动时扫描 `@MQSubscriber`） |
| `MqMessage{,Consumer,ConsumerItem}Biz` | 三表持久化 |
| `@MQSubscriber(topic, tag)` | 方法/类级订阅注解 |
| `BaseMo` + `<Module>BaseMo` | 消息载体基类（tenantId / 操作时间 / 操作人） |

### 推荐技术栈

- Spring Boot 3 + Java 17/21
- **RocketMQ 5.x**（PushConsumer + 事务消息基础设施）
- MongoDB / MySQL（三表持久化）
- Redis（业务幂等键）
- 钉钉/飞书 Webhook（异常告警通道）

### 演进路径

| 版本 | 加什么 |
|---|---|
| v1 MVP | 三表 + 6 核心类 + 业务幂等键 + 钉钉告警 |
| v2 可靠 | **修上面 5 个已知坑**（精确异常 / 状态机闭环 / 补偿 job / 跨线程 / DLQ） |
| v3 可观察 | Prometheus 指标 / 链路追踪 / 多 Broker 适配 |

### 选型对比

| 方案 | 适合 | 不适合 |
|---|---|---|
| **本编程模型（自研抽象层）** | 中小体量、需要可观察性兜底、想要统一规范、Mo 强类型契约 | 千万级 TPS、严格 exactly-once |
| **RocketMQ 5.x 事务消息（原生）** | 大体量、严格事务一致、信任 broker | 团队不熟 RocketMQ、想要多 Broker 适配 |
| **Spring Cloud Stream + Binder** | 多 Broker 声明式订阅、轻量 | 需要细粒度控制、定制化幂等表 |

新项目首选**本编程模型** — 前提是 v2 把 5 个已知坑先补上。

---

## 零代码开发实例

| 文件 | 作用 |
|---|---|
| `<module>/mq/mo/*Mo.java` | 业务消息载体 |
| `<module>/mq/MQ<Module>Topic.java` | 主题常量 |
| `<module>/{listener\|mq/listener}/*MsgListener.java` | 订阅类 |
| `ygg-mq/service/MqMessageService.java` | 框架核心：produce / consumer 路由 |
| `ygg-mq/rocketmq/MqProducerProxy / MqConsumerProxy` | RocketMQ 适配 |
| `ygg-mq/biz/MqMessage*Biz.java` | 三表持久化 |
| `ygg-mq/core/MqSender.java` | 业务侧统一入口 |

## 注意事项

1. **不要在 listener 里写长事务/重逻辑** — listener 用线程池并行调用，单条消息处理时长应 < 1s；耗时业务用 listener 触发新任务/MQ 二次投递。
2. **listener 异常不要自己 catch 全吞** — 抛出来让框架记 `errorMsg`，钉钉告警可发现。
3. **transactional 默认 true** — 除非明确要"立即投递"（如 broadcast 心跳），否则用事务消息。
4. **Mo 字段精简** — 只放业务键和必要 metadata，不要把整个领域对象塞进去。需要详细数据时消费侧按 ID 回查。
