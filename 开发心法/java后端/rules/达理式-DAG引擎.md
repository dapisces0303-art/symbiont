---
paths: "**/*.java"
---

# 达理式 — DAG 引擎设计

> 凡是用户要"画"出来的业务（流程、ETL、自动化、表单嵌套），都用 `{nodes, lines, config}` 三件套。

## 何时套用

- 业务有"上一步 / 下一步"、"分支 / 汇总"、"配置图"形态
- 需要可视化编辑、可序列化、可遍历
- 不同节点类型有共同"形状"（key、坐标、连线）但不同语义

## 骨架

```java
// 1. 流程容器：节点 + 连线 + 配置
@Data
public class Flow implements Serializable {
    private FlowConfig config;
    private List<Node> nodes;
    private List<Line> lines;

    public Node findNode(String key) { /* 线性查找 */ }
    public Node findNextNode(String key) { /* lines 中找 fromKey == key */ }
    public Node findPrevNode(String key) { /* lines 中找 toKey == key */ }
    public Node findStartNode() { /* 没有入边的节点 */ }
}

// 2. 连线：from/to + 可选标签
@Data
public class Line implements Serializable {
    private String fromKey;
    private String toKey;
    private String label;  // 可选：分支条件等
}

// 3. 节点：见 [达理式-Schema驱动.md]
```

## DAG 字段推导：懒计算 + 记忆化

```java
public abstract class Stage {
    private List<Field> fields;
    private String sql;
    public boolean isReady() { return sql != null; }       // 缓存标志
    public abstract void mergeStage(Stage... upstreams);   // 上游字段合并到本节点
}

public class StageFlow {
    private boolean isAnalyzed() { return stages.stream().allMatch(Stage::isReady); }

    public void analyze() { analyzeStage(findInputStages()); }
    private void analyzeStage(List<Stage> stageList) {
        if (isAnalyzed()) return;
        for (Stage stage : stageList) {
            for (Stage next : findNextNoReadyStages(stage.getKey())) {
                if (next.isMergeStage()) {                       // 多入边
                    List<Stage> prevs = findPrevStages(next.getKey());
                    if (prevs.stream().allMatch(Stage::isReady)) {
                        next.mergeStage(prevs.toArray(new Stage[0]));
                    }
                } else {
                    next.mergeStage(findPrevStage(next.getKey()));
                }
            }
        }
        analyzeStage(stageList);                                  // 递归直到全部 ready
    }
}
```

## 延迟队列处理依赖（拓扑排序简化版）

```java
public void findCollectionByNodeKey(List<Node> nodes, Map<String, String> result, List<String> allKeys) {
    List<Node> findLater = new ArrayList<>();
    for (Node node : nodes) {
        if (依赖的上游已在 result) result.put(node.getKey(), 上游的值);
        else if (依赖的节点存在) findLater.add(node);              // 暂存
    }
    if (!findLater.isEmpty()) findCollectionByNodeKey(findLater, result, allKeys);
}
```

## 零代码开发实例

| 引擎 | 容器 | 节点抽象 | 连线 | 路径 |
|---|---|---|---|---|
| 数据工厂 | `StageFlow` | `Stage`（9 种子类） | `StageLine` | `dev/etl/` |
| 流程引擎 | `Flow` | `FlowNode`（5 种子类） | `FlowLine` | `dev/workflow/` |
| 智能助手 v2 | `RpaFlow` | `RpaNode`（10+ 种） | `RpaLine` | `dev/rpasecond/` |

5 大引擎共用同一套图遍历模板。

## 注意事项

1. **节点查找用 helper 方法**：`findNode/findNextNode/findPrevNode/findStartNode`，让业务代码读起来像 DSL——**不要让业务代码直接遍历 `nodes` / `lines`**。
2. **支持嵌套**：某种节点（如 `BranchNode`）内部是子流程时，让它持有 `List<Flow>`（递归结构，参考 ygg `BranchNode.flows`）。
3. **校验与执行分离**：`Flow.validate()` 检查配置完整性；执行是另一套调用链——见 [达理式-节点动作框架.md](达理式-节点动作框架.md)。
