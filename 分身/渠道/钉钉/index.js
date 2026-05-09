const { DWClient, TOPIC_ROBOT, EventAck } = require('dingtalk-stream');
const { execFile } = require('child_process');
const { promisify } = require('util');
const axios = require('axios');

const execFileAsync = promisify(execFile);

const CLIENT_ID = 'dingjravmscqn28k6ghv';
const CLIENT_SECRET = 'OiEmVsZJA-4_RcRXI0N7AWCIEs4DGofw2a50CMD09ebTsgXkVViPUuntav58hUsj';

// 调用OpenClaw agent处理消息
async function askOpenClaw(userMessage, senderId) {
  try {
    const { stdout } = await execFileAsync('/usr/bin/openclaw', [
      'agent',
      '--message', userMessage,
      '--to', 'dingtalk:' + senderId,
      '--json',
      '--log-level', 'silent'
    ], {
      timeout: 120000,
      cwd: '/root',
      env: { ...process.env, NODE_OPTIONS: '--max-old-space-size=512' }
    });

    // stdout可能包含插件日志行 + JSON，需要找到JSON部分
    const lines = stdout.trim().split('\n');
    // 从后往前找第一个以}结尾的行，然后往前拼出完整JSON
    let jsonStr = '';
    let braceCount = 0;
    for (let i = lines.length - 1; i >= 0; i--) {
      const line = lines[i];
      jsonStr = line + '\n' + jsonStr;
      braceCount += (line.match(/\{/g) || []).length;
      braceCount -= (line.match(/\}/g) || []).length;
      if (braceCount === 0 && jsonStr.trim().startsWith('{')) break;
    }

    try {
      const parsed = JSON.parse(jsonStr.trim());
      // openclaw agent --json 输出格式: result.payloads[].text
      if (parsed.result && parsed.result.payloads) {
        const texts = parsed.result.payloads
          .map(p => p.text)
          .filter(Boolean);
        if (texts.length > 0) return texts.join('\n');
      }
      // 兜底：直接取常见字段
      if (parsed.reply) return parsed.reply;
      if (parsed.text) return parsed.text;
      if (parsed.content) return parsed.content;
    } catch {}

    return '抱歉，我暂时无法回复。';
  } catch (err) {
    console.error('[openclaw error]', err.stderr || err.message);
    return '抱歉，处理消息时出错了，请稍后再试。';
  }
}

// 通过sessionWebhook回复
async function replyDingTalk(sessionWebhook, text, senderStaffId, accessToken) {
  try {
    await axios.default.post(sessionWebhook, {
      msgtype: 'text',
      text: { content: text },
      at: { atUserIds: [senderStaffId], isAtAll: false }
    }, {
      headers: { 'x-acs-dingtalk-access-token': accessToken }
    });
    console.log('[dingtalk] reply sent');
  } catch (err) {
    console.error('[dingtalk reply error]', err.response ? err.response.data : err.message);
  }
}

const processing = new Set();

const client = new DWClient({
  clientId: CLIENT_ID,
  clientSecret: CLIENT_SECRET,
  debug: false,
});

client.registerCallbackListener(TOPIC_ROBOT, async (res) => {
  const msg = JSON.parse(res.data);
  const userText = msg.text && msg.text.content ? msg.text.content.trim() : '';
  const { senderStaffId, sessionWebhook, senderNick, msgId } = msg;

  if (!userText || processing.has(msgId)) {
    client.socketCallBackResponse(res.headers.messageId, { status: EventAck.SUCCESS });
    return;
  }

  processing.add(msgId);
  console.log('[dingtalk] ' + senderNick + ': ' + userText);

  try {
    const accessToken = await client.getAccessToken();
    const reply = await askOpenClaw(userText, senderStaffId);
    await replyDingTalk(sessionWebhook, reply, senderStaffId, accessToken);
  } catch (err) {
    console.error('[error]', err.message);
  }

  processing.delete(msgId);
  client.socketCallBackResponse(res.headers.messageId, { status: EventAck.SUCCESS });
});

client.registerAllEventListener((msg) => {
  return { status: EventAck.SUCCESS };
});

client.connect();
console.log('[dingtalk-bridge] started, waiting for messages...');
