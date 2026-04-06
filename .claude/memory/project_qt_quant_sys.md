---
name: project_qt_quant_sys
description: QT量化交易系统 — 当前活跃项目，Java后端moonlight负责数据中心+行情中心+交易层+风控层
type: project
---

**项目路径**: /Users/dalihuang/IdeaProjects/japan/qt_quant_sys
**项目简称**: qt_quant_sys / QT量化
**当前阶段**: 需求分析 → 设计

## 技术栈
- **JDK**: 17
- **框架**: Spring Boot 3.5.12 + Spring Cloud 2025.0.1
- **脚手架**: RuoYi-Cloud-Plus 2.6.0 (org.dromara)
- **ORM**: MyBatis-Plus 3.5.16
- **数据库**: MySQL（结构化）+ TDengine（时序）+ Redis（热数据）
- **消息队列**: RocketMQ（Java⇔Python 通信标准接口）
- **认证**: SaToken 1.44.0
- **构建**: Maven 3.8.5

## 模块分工
| 模块 | 负责人 | 路径 |
|------|--------|------|
| 数据中心 | moonlight（达理/彗行） | ruoyi-modules/qt-data-center |
| 行情中心 | YL | ruoyi-modules/qtservice-market-quote |
| 中台算力服务 | YL | ruoyi-modules/qt-quant-research |
| 中台投研服务 | YL | - |
| 交易层 | moonlight | ruoyi-modules/qtservice-trade-adapter |
| 风控层 | moonlight | - |

## 当前需求批次
**路径**: claude/需求/20260405量化交易系统需求/
**原始需求**: 原始需求文件/量化系统功能菜单-md格式版.md（权威）
**过程文件**: 需求实现过程文件/

## Why: 重要决策背景
- Python团队负责算法层，Java通过MQ交互，无特殊需求不走HTTP
- 项目已有架构师初始化的骨架代码，接手开发
- 先把后台管理弄好，有复杂交互先梳理需求再动手
