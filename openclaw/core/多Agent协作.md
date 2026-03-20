# OpenClaw 多Agent协作（sessions_spawn）

## 核心机制

`sessions_spawn` 是**完全异步、非阻塞**的。调用后立即返回，不等待子agent完成。

## 调用参数

| 参数 | 必需 | 说明 |
|------|------|------|
| `task` | 是 | 任务指令 |
| `agentId` | 否 | 指定子agent |
| `model` | 否 | 运行时覆盖模型 |
| `thinking` | 否 | 思考模式 |
| `runTimeoutSeconds` | 否 | 超时时间 |
| `attachments` | 否 | 内联文件数组 |

## 返回值

调用立即返回：
```json
{ "status": "accepted", "runId": "xxx", "childSessionKey": "xxx" }
```

子agent完成后，通过"公告步骤"将最终回复发回请求者频道，包含运行时长、token数等统计信息。

## 嵌套深度

通过 `maxSpawnDepth` 控制：
- 主agent（深度0）→ 子agent（深度1）→ 子子agent（深度2，禁止再生成）

## 资源限制

- 全局最大并发：8个子agent
- 每agent默认：5个活跃子agent
- 60分钟后自动存档会话

## 当前问题与经验

### spawn是异步的，主agent无法同步获取结果
- spawn后子agent独立运行，结果通过消息投递回来
- **不适合**需要即时回复的场景（如用户问"1+1等于多少"）
- **适合**并行处理多个独立任务、后台分析等

### 最佳实践
- 简单问题：主agent直接回答，不要spawn
- 需要并行处理：spawn多个子agent各自执行
- spawn后应告知用户"已安排处理，稍后回复"，但不能把这当作最终回答
