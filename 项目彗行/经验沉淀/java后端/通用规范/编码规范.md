---
paths:
  - "**/*.java"
---

# 编程规范

## DDD 领域编程模型

### 分层职责
- **controller**：对外提供接口，只做参数组装和校验，调用 service 实现业务
- **service**：模块对外的业务门面，引入多个本模块 Biz 和外部模块 Service 协同完成业务。接口命名意义重大，一个接口只做一件事
- **biz**：dao 之上的封装层，提供职责单一的细粒度对象操作。只在模块内部使用，尽量不抛异常（异常在 service 层抛出）
- **聚合 biz**：涉及多表操作又不适合放 service 层的，可引入多个 Biz 和聚合 Dao
- **dao**：只对本表 biz 可见，处理数据库 SQL 相关方法
- **entity**：直接包下只放数据库映射实体，必须加映射注解

### 调用规则
- controller → service → biz → dao，**只允许上级调用下级，不允许跨级**
- 同一应用内 service 间可互相引用
- 模块间只允许通过 service 调用

### 模块设计
- 一个模块由相对内聚的几张表组成，有单独的包名
- 模块内高内聚，模块间低耦合
- 一个模块可提供多个 controller（如后台管理接口/前端用户接口）和多个 service（如 UserService + AuthService）

## 接口设计
- 接口第一个参数一般为当前操作用户（"谁"干了什么事）
- 参数超过3个或参数不稳定的要封装请求参数对象
- 参数校验失败提示要写清楚，让调用方明确知道具体问题
- 框架层提供的基础 CRUD 不能作为万能接口，关键业务必须单独提供（如 auditProduct、onlineProduct）

## 命名

### 通用
- 抽象类以 `Abstract` 开头；异常类以 `Exception` 结尾；测试类以 `Test` 结尾
- 包名全小写，单数形式（`com.example.service`，不是 `services`）
- 模块用 2 字母小写缩写（如 `dev/uc/oc/co/rc/wx`），具体由项目定

### 类前缀/后缀

| 角色 | 形态 | 实例 |
|---|---|---|
| Controller | `XxxCtrl` | `DataflowCtrl` |
| 命令对象（CQRS-like） | `CXxx` | `CDataflowRefreshData` |
| Service 接口 | `IXxxService` | `IDataflowService` |
| Service 实现 | `XxxService` | `DataflowService` |
| Biz | `XxxBiz` | `DataflowBiz` |
| DAO/Mapper | `XxxDao` / `XxxMapper` | `DataflowDao` |
| MQ 消息对象 | `XxxMo` | `DevFormDataChangeMo` |
| MQ Listener | `XxxMsgListener` | `DataflowFormDataOpMsgListener` |
| 节点/动作实现 | `XxxImpl` | `NoticeWechatImpl` |

### 包结构

模块内按职责分子包：`{ctrl, cmd, biz, dao, mapper, model, service, mq/listener, domain}`
（`domain` 用于复杂模块的核心业务逻辑，如 dataflow / rpa / workflow）

## 代码风格
- 阿里巴巴编程规范
- 方法单一职责：一个方法只做一件事，超过 80 行考虑拆分
- 绝大部分场景用 MyBatis 自带方法，除非对 SQL 性能有特殊要求
- 引入新 pom 依赖时在框架文档说明其作用
- 工具类：能用框架层的用框架层，框架没有的先完善框架层
