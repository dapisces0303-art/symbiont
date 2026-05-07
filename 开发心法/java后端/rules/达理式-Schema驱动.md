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

## 完整实例：组件树（Schema 驱动的极致形态）

ygg 把"表单 / 视图 / 仪表盘 / 字段"统一为同一棵 Component 树——这是本范式最完整的应用。

```
Component（统一基类，带 componentName）
├─ ContainerComponent implements IContainerComponent     ← 可包含子组件
│  ├─ FormView                  ← 表单（容器）
│  ├─ TableView / Dashboard / GanttView / Tab / GridLayout / ...
│  └─ JsonForm ★               ← 双重身份：既是 Input 又是 Container（子表单）
└─ InputComponent              ← 输入字段（数据载体，35+ 种）
   └─ TextInput / DatePicker / UserSelect / AttachmentUploader / ReferenceData / ...
```

### 容器递归

```java
public interface IContainerComponent {
    void addComponent(Component component);
    List<Component> getComponents();
    List<ButtonView> findButtonViews();    // 递归找子树中所有按钮
}
```

任何容器持有 `List<Component> components` → 树形遍历模板，递归找子组件 / 按钮 / 清理冗余属性。

### 数据-UI 二象性

`InputComponent.toJsonField()` 把"组件配置"转成"数据 schema"：**一个对象同时承载前端 UI、后端字段、业务规则源、跨引擎引用**。

```java
JsonField field = inputComponent.toJsonField();   // UI 组件 → 数据字段
```

用户拖拽生成的 UI 即数据库 schema 即业务规则源——这是低代码"配置即代码"的核心。

## 适用边界（CRITICAL）

判断是否该用这套——一个标准：**对象是用户在前端配置出来的，还是开发者写代码定义的？**

| 场景 | 适合度 |
|---|---|
| 低代码/无代码平台、表单引擎、可视化报表、流程/DAG 编辑器 | ✅ 这是核心基础设施 |
| 用户拖拽生成业务的配置化中台 | ✅ |
| 普通 SaaS（CRM / 订单 / 资产）、固定 schema 业务 | ⚠️ 过度设计，普通 `@Entity` / `@Data` 即可 |
| 微服务后端、内部 API | ❌ 这套面向"用户配置"，不面向"开发者业务对象" |

**误用警告**：35+ 个 InputComponent 子类不是抽象的胜利，是低代码业务积累的厚度。其他项目无脑照搬等于把多年业务包袱背过去。**只用核心机制（多态反序列化 + 容器递归 + 数据-UI 二象性），不要照搬具体子类**。

## 注意事项

1. **类型字段命名一致**：项目内统一用 `type`，不要 `componentName/stageType/nodeName` 多套并存。
2. **schema 类纯数据**：`@Data` + 字段 + helper accessors，不要塞业务逻辑——业务逻辑放 service/biz。
3. **`isXxx()` 便利方法别滥用**：超过 5 个就该考虑用 enum 的 `is*` 方法或 visitor，否则父类膨胀。
4. **容器遍历用 `IContainerComponent` 接口**：业务代码不依赖具体容器子类，递归更简洁。
