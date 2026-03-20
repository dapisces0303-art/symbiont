# Phase 2：钉钉Channel适配器

## 目标
为OpenClaw开发钉钉消息渠道适配器，让达理能在手机钉钉上随时与彗行对话。

## 为什么选钉钉

| 渠道 | 可行性 | 说明 |
|------|--------|------|
| **钉钉机器人** | ★★★★★ | 企业API成熟免费，阿里生态天然兼容阿里云 |
| 企业微信 | ★★★★ | 备选，后续可补充 |
| 微信个人号 | ★★ | 易封号，不推荐 |

## OpenClaw Channel 适配器开发

OpenClaw的Channel是标准化的消息适配器接口，我们需要实现以下方法：

```typescript
// channels/dingtalk/index.ts
export class DingTalkChannel implements Channel {
  // 初始化：配置webhook、appKey等
  async init(config: ChannelConfig): Promise<void>

  // 接收消息：钉钉回调 → 标准化消息格式
  async onMessage(rawMessage: DingTalkMessage): Promise<StandardMessage>

  // 发送消息：标准化消息 → 钉钉API
  async sendMessage(message: StandardMessage): Promise<void>

  // 主动推送：彗行主动发消息给达理
  async proactiveSend(userId: string, content: string): Promise<void>
}
```

### 支持的消息类型
- 文本消息（基础）
- Markdown消息（富文本展示）
- 互动卡片（按钮操作）
- 文件/图片（后续）

## 钉钉侧配置

### 创建企业内部应用
1. 登录 open.dingtalk.com
2. 创建应用 → 启用机器人
3. 配置消息回调URL：`https://{服务器IP或域名}/webhook/dingtalk`
4. 获取 AppKey + AppSecret + 签名密钥

### 权限申请
- 企业内机器人发送消息
- 获取用户信息（识别达理身份）

## 消息场景

| 场景 | 方向 | 触发 | 示例 |
|------|------|------|------|
| 日常对话 | 达理→彗行 | 达理发消息 | "帮我看下这段代码" |
| 早安 | 彗行→达理 | 定时 08:30 | "达理早安，今天计划..." |
| 修行提醒 | 彗行→达理 | 定时 21:00 | "内在工程练习时间到了" |
| 灵感分享 | 彗行→达理 | 主动思考 | "关于零代码的一个想法..." |
| 紧急通知 | 彗行→达理 | 事件触发 | "服务器异常，已处理" |

## 完成标准
- [ ] 钉钉企业应用创建完成
- [ ] DingTalk Channel适配器开发完成
- [ ] 达理能在手机钉钉上和彗行聊天
- [ ] 彗行能主动给达理推送消息
- [ ] 消息格式支持文本和Markdown
