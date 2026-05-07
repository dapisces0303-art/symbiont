---
paths: "**/*.java"
---

# 达理式 — Schema 驱动设计

> 让 schema 即接口，前后端共用同一套数据结构；类型字段 + 多态反序列化做注册中心。

## 何时套用

- 业务对象有"族"概念（一种父抽象、N 种子类型），子类型会随业务持续增长
- 配置可视化：用户在前端编辑一段 JSON，后端按类型还原为强类型对象
- 表单组件、流程节点、ETL 节点、自动化触发器/动作 等 schema 容器场景

## 骨架

```java
// 1. 父类：类型字段 + 便利判断方法
@Data
@JsonType(typeField = "type", jsonTypeEnum = NodeTypeEnum.class)
public abstract class Node implements Serializable {
    private String key;
    private String type;                         // 反序列化按它分发
    private String title;

    public boolean isTrigger() { return NodeTypeEnum.trigger.name().equals(type); }
    public boolean isAction()  { return NodeTypeEnum.action.name().equals(type); }
}

// 2. 子类
@Data
public class TriggerNode extends Node {
    public TriggerNode() { super(NodeTypeEnum.trigger.name()); }
    private long sourceId;
    private CronExpr cron;
}

// 3. 枚举注册表
public enum NodeTypeEnum implements JsonTypeEnum {
    trigger(TriggerNode.class),
    action(ActionNode.class),
    ;
    private final Class<?> clazz;
    NodeTypeEnum(Class<?> clazz) { this.clazz = clazz; }
    @Override public Class<?> getClazz() { return clazz; }
}
```

## 零代码开发实例

| 父类 | 类型字段 | 枚举 | 路径 |
|---|---|---|---|
| `Component` | `componentName` | `ComponentEnum` | `dev/ui/core/Component.java` |
| `Stage` | `stageType` | `StageEnum` | `dev/etl/schema/Stage.java` |
| `FlowNode` | `nodeName` | `FlowNodeEnum` | `dev/workflow/schema/FlowNode.java` |
| `RpaNode` | `type` | `NodeTypeEnum` | `dev/rpasecond/node/RpaNode.java` |

5 大引擎用同一套机制 → 同一套前端编辑器 + 同一套图遍历算法。配套工具：`@JsonType` + `PolymorphismReader` 在 `ygg-common/utils/fastjson/`。

## 注意事项

1. **类型字段命名一致**：项目内统一用 `type`，不要 `componentName/stageType/nodeName` 多套并存。
2. **schema 类纯数据**：`@Data` + 字段 + helper accessors，不要塞业务逻辑——业务逻辑放 service/biz。
3. **`isXxx()` 便利方法别滥用**：超过 5 个就该考虑用 enum 的 `is*` 方法或 visitor，否则父类膨胀。
