{
  "env": {
      "HTTP_PROXY": "http://127.0.0.1:7890",
      "HTTPS_PROXY": "http://127.0.0.1:7890",
      "http_proxy": "http://127.0.0.1:7890",
      "https_proxy": "http://127.0.0.1:7890",
      "ANTHROPIC_BASE_URL": "https://ark.cn-beijing.volces.com/api/coding",
      "ANTHROPIC_AUTH_TOKEN": "f05f117b-8627-4ff3-8f1f-3baf27b0deb8",
      "ANTHROPIC_DEFAULT_HAIKU_MODEL": "doubao-seed-2.0-lite",
      "ANTHROPIC_DEFAULT_OPUS_MODEL": "doubao-seed-2.0-pro",
      "ANTHROPIC_DEFAULT_SONNET_MODEL": "doubao-seed-2.0-code",
      "ANTHROPIC_MODEL": "doubao-seed-2.0-pro",
      "ANTHROPIC_REASONING_MODEL": "glm-5.1",
      "API_TIMEOUT_MS": "6000000",
      "CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING": "1",
      "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  },
  "model": "opus",
  "language": "简体中文",
  "permissions": {
    "allow": [
      "Bash(mvn:*)",
      "Bash(grep:*)",
      "Bash(find:*)",
      "Bash(jq:*)",
      "Bash(which:*)",
      "Bash(ls:*)",
      "Bash(mkdir:*)",
      "Bash(git status:*)",
      "Bash(git diff:*)",
      "Bash(git log:*)",
      "Bash(git branch:*)",
      "WebSearch"
    ]
  }
}
