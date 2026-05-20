# Hermes Agent 精简技术报告

## 银行内网 AI 岗位助手项目

**项目名称**: hermes-agent-slim
**基于版本**: Hermes Agent v0.14.0 (MIT License, Nous Research)
**精简版本**: v0.14.0-slim
**报告日期**: 2026-05-20
**报告人**: 技术团队

---

## 一、项目背景与目标

### 1.1 背景

我部门拟基于开源 AI Agent 框架 Hermes Agent，打造面向银行内网环境的 AI 岗位助手。原始 Hermes Agent 是一个功能强大的通用 AI Agent 平台，支持 20+ 消息平台集成、31+ LLM Provider、大量外部云服务。但其庞大的代码量和复杂的外部依赖不适合银行内网的隔离环境部署。

### 1.2 目标

1. **移除所有不可用的外部服务依赖** — 银行内网无外网访问
2. **精简为 OpenAI 兼容 API 架构** — 通过内网私有部署的 LLM 服务调用
3. **保留核心 Agent 能力** — 对话循环、工具调用、记忆、技能学习
4. **保留 Web Dashboard** — 作为非技术人员的主要交互入口
5. **保留浏览器自动化** — 用于内网网页操作
6. **确保安全合规** — 工具审批、凭据管理、审计日志

---

## 二、原始架构分析

### 2.1 技术栈

| 层级 | 技术 |
|------|------|
| 后端语言 | Python 3.11+ (主要) |
| 前端 | React 19 + TypeScript + Vite + Tailwind CSS |
| Web 框架 | FastAPI (Dashboard) + aiohttp (API Server) |
| 数据库 | SQLite (会话存储 + FTS5 全文搜索) |
| Agent 架构 | ReAct 循环 (推理-行动-观察) |
| 部署 | Docker + docker-compose |

### 2.2 原始代码规模

| 指标 | 数值 |
|------|------|
| 总源码行数 | ~964,412 行 |
| Python 代码 | 859,499 行 (89%) |
| TypeScript/TSX/JS | 91,038 行 (9%) |
| Python 文件数 | 1,775 |
| 前端文件数 | 415 |
| 总文件数 (不含 node_modules/.git) | ~3,622 |

### 2.3 原始架构分层

```
┌─────────────────────────────────────────────────┐
│              用户交互层                           │
│  CLI │ Web Dashboard │ TUI │ 20+ 消息平台        │
├─────────────────────────────────────────────────┤
│              网关层                               │
│  gateway/run.py (854KB) — 全平台消息路由          │
│  API Server — OpenAI 兼容 /v1/chat/completions   │
│  MCP Server — Model Context Protocol (stdio)     │
├─────────────────────────────────────────────────┤
│              Agent 核心层                         │
│  conversation_loop.py — ReAct 对话循环            │
│  prompt_builder.py — 系统提示词构建               │
│  tool_executor.py — 工具调度执行                  │
│  context_compressor.py — 上下文压缩               │
│  memory_manager.py — 会话记忆管理                 │
│  credential_pool.py — 多凭据池                    │
│  curator.py — 技能自我改进                        │
├─────────────────────────────────────────────────┤
│              工具层                               │
│  40+ 内置工具: terminal / browser / file / web    │
│  code_execution / delegation / kanban / vision    │
│  MCP Bridge / skills / approval                   │
├─────────────────────────────────────────────────┤
│              模型传输层                            │
│  transports/ — OpenAI / Anthropic / Bedrock 等    │
│  providers/ — 声明式 Provider Profile 注册         │
│  plugins/model-providers/ — 31+ Provider 插件     │
├─────────────────────────────────────────────────┤
│              存储层                               │
│  SQLite state.db — 会话/消息 + FTS5 全文搜索      │
│  SQLite kanban.db — 多 Agent 任务板               │
└─────────────────────────────────────────────────┘
```

### 2.4 外部依赖全景

| 类别 | 数量 | 具体服务 |
|------|------|----------|
| LLM Provider | 31+ | OpenRouter、Anthropic、OpenAI/Codex、Google Gemini、NVIDIA NIM、xAI、Kimi、MiniMax、z.ai/GLM、DeepSeek、Qwen、HuggingFace 等 |
| 消息平台 | 20+ | Telegram、Discord、Slack、WhatsApp、Signal、Matrix、Email、SMS、钉钉、飞书、企业微信、QQ 等 |
| 搜索服务 | 3 | Exa、Firecrawl、Parallel Web |
| 媒体服务 | 4 | fal.ai（图片）、Edge TTS、ElevenLabs（语音）、Browserbase（浏览器云） |
| 云沙箱 | 4 | Modal、Daytona、Vercel、SSH |
| 其他 | 5+ | Honcho AI、Google Workspace、Spotify、Skills Hub、Mistral |

---

## 三、精简策略与原则

### 3.1 精简原则

1. **最小可用** — 保留 Agent 运行的最小核心集
2. **OpenAI 兼容** — 只保留 chat_completions 传输层，支持任何 OpenAI 兼容的内网 LLM 服务
3. **安全优先** — 保留工具审批流程、凭据管理、审计能力
4. **渐进式** — 每个阶段可独立 commit 和回滚

### 3.2 删除决策矩阵

| 决策因素 | 删除 | 保留 |
|----------|------|------|
| 需要外网访问 | ✓ | |
| 内网有替代方案 | ✓ | |
| 核心功能依赖 | | ✓ |
| 银行合规要求 | | ✓ |
| 部署必需 | | ✓ |

---

## 四、精简详情

### 4.1 消息平台集成精简

**删除**: 28 个平台适配器 (gateway/platforms/)
- Discord (250KB), Telegram (244KB), Slack (129KB), Feishu (210KB), WeChat (82KB), WhatsApp (54KB), Matrix (115KB), Signal (63KB), DingTalk (60KB), WeCom (65KB), Yuanbao (192KB) 等
- 共删除 ~50,000 行平台适配代码

**保留**:
- `api_server.py` (153KB) — OpenAI 兼容 API Server，支持 `/v1/chat/completions`
- `base.py` (161KB) — 平台适配器基类
- `helpers.py` (10KB) — 共享工具函数

**理由**: 银行内网无法访问外网消息平台。API Server 提供标准 RESTful 接口，可被任何内网系统调用。

### 4.2 LLM Provider 精简

**删除**: 30 个 Provider 插件 (plugins/model-providers/)
- OpenRouter, Anthropic, Nous, Novita, NVIDIA, xAI, Kimi, MiniMax, z.ai, DeepSeek, Qwen, HuggingFace, Xiaomi, Arcee, StepFun, OpenCode, Copilot, Gemini, Bedrock, Azure Foundry 等

**删除**: 6 个专用适配器 (agent/)
- `anthropic_adapter.py` (94KB), `bedrock_adapter.py` (50KB), `gemini_native_adapter.py` (34KB), `gemini_cloudcode_adapter.py` (34KB), `azure_identity_adapter.py` (23KB), `codex_responses_adapter.py` (49KB)

**删除**: 7 个传输层适配器 (agent/transports/)
- `anthropic.py`, `bedrock.py`, `codex.py`, `codex_app_server.py`, `codex_app_server_session.py`, `codex_event_projector.py`, `hermes_tools_mcp_server.py`

**保留**:
- `chat_completions.py` — OpenAI 兼容协议传输层
- `base.py` — 传输层基类
- `types.py` — 共享类型定义
- `custom/` Provider 插件 — 允许配置任意 base_url + api_key

**理由**: 银行内网 LLM 服务（vLLM/TGI/Ollama）均通过 OpenAI 兼容 API 暴露，无需专有协议适配器。

### 4.3 工具集精简

**删除的工具**:
| 工具 | 行数 | 删除理由 |
|------|------|----------|
| `x_search_tool.py` | 14KB | X/Twitter 搜索，需外网 |
| `discord_tool.py` | 34KB | Discord 集成，需外网 |
| `image_generation_tool.py` | 41KB | fal.ai 图片生成，需外网 |
| `video_generation_tool.py` | 21KB | 视频生成，需外网 |
| `voice_mode.py` | 38KB | 语音交互模式 |
| `computer_use/` (5 文件) | ~30KB | GUI 控制，服务器无 GUI |
| `yuanbao_tools.py` | 736行 | Yuanbao 平台专用 |

**精简的工具**:
| 工具 | 变化 | 说明 |
|------|------|------|
| `send_message_tool.py` | 2024→461 行 (-77%) | 移除所有平台发送函数，保留通用 adapter 路由 |
| `terminal_tool.py` | 精简 | 移除 Modal/Daytona/Vercel/SSH/Singularity 环境支持 |
| `browser_tool.py` | 保留 | 保留 Playwright 本地浏览器（移除 Browserbase 云服务引用） |

**删除的沙箱环境**:
- `modal.py`, `managed_modal.py`, `modal_utils.py` — Modal 云沙箱
- `daytona.py` — Daytona 云沙箱
- `vercel_sandbox.py` — Vercel 云沙箱
- `ssh.py` — SSH 远程执行
- `singularity.py` — Singularity 容器

**保留**: `local.py`（本地执行）, `docker.py`（Docker 沙箱）, `base.py`（基类）, `file_sync.py`（文件同步）

### 4.4 网关精简

**gateway/run.py** (854KB → 精简约 3,500 行):
- 移除 20+ 平台适配器创建逻辑，仅保留 API_SERVER
- 移除 Telegram Topic 模式管理系统 (~500 行)
- 移除 Discord 语音频道系统 (~275 行)
- 移除 Voice Mode 基础设施 (~250 行)
- 移除平台专用授权映射 (~270 行)
- 移除 Teams Pipeline 集成 (~65 行)
- 移除 WhatsApp Identity 模块引用
- 简化 `_UPDATE_ALLOWED_PLATFORMS` 为仅 LOCAL + API_SERVER

### 4.5 CLI 和认证精简

**hermes_cli/gateway.py** (5438→4256 行, -1182 行):
- 清空 `_PLATFORMS` 列表（从 19 个平台到 0）
- 删除 10 个平台专用 setup 函数
- 清空 setup 分发表
- 移除平台专用状态检查逻辑
- 移除 Windows-Matrix 兼容性门控

**其他 CLI 文件修改**:
- `hermes_cli/main.py`: 保护 anthropic/azure/bedrock adapter 的延迟 import
- `hermes_cli/voice.py`: 保护 voice_mode import
- `hermes_cli/web_server.py`: 保护 anthropic/tui_gateway import
- `agent/conversation_loop.py`: 保护 anthropic/codex adapter import
- `agent/account_usage.py`: 保护 anthropic adapter import
- `run_agent.py`: codex adapter import 改为 try/except + lambda stub

### 4.6 技能和插件精简

**保留的 Skills (7)**:
| 技能 | 用途 |
|------|------|
| `data-science/` | 数据分析与可视化 |
| `devops/` | 运维自动化支持 |
| `mcp/` | MCP 协议集成 |
| `note-taking/` | 知识管理 |
| `productivity/` | 办公效率提升 |
| `research/` | 信息检索与研究 |
| `software-development/` | 代码开发辅助 |

**保留的 Optional-Skills (6)**:
| 技能 | 用途 |
|------|------|
| `devops/` | 运维进阶 |
| `finance/` | 金融业务相关 |
| `mcp/` | MCP 进阶集成 |
| `productivity/` | 办公进阶 |
| `research/` | 研究进阶 |
| `software-development/` | 开发进阶 |

**删除的 Skills (18)**:
apple, autonomous-ai-agents, creative, diagramming, dogfood, domain, email, gaming, gifs, github, index-cache, inference-sh, media, mlops, red-teaming, smart-home, social-media, yuanbao

**保留的 Plugins (9)**:
| 插件 | 用途 |
|------|------|
| `browser/` | 浏览器自动化 |
| `context_engine/` | 上下文引擎 |
| `disk-cleanup/` | 磁盘清理 |
| `kanban/` | 多 Agent 任务板 |
| `memory/` | 记忆管理 |
| `model-providers/custom/` | 自定义 LLM Provider |
| `observability/` | 可观测性 |
| `platforms/` | 平台插件桥接 |
| `web/` | Web Dashboard 插件 |

**删除的 Plugins (7)**:
example-dashboard, google_meet, hermes-achievements, image_gen, spotify, teams_pipeline, video_gen

### 4.7 基础设施精简

**删除的目录**:
| 目录 | 说明 |
|------|------|
| `website/` | Docusaurus 文档网站 |
| `ui-tui/` | 终端 UI (React Ink) |
| `tui_gateway/` | TUI WebSocket 网关 |
| `acp_adapter/` + `acp_registry/` | IDE (VS Code) 集成 |
| `nix/` | Nix 打包支持 |
| `packaging/` | Homebrew 打包 |
| `docs/` | PDF 规格文档 |
| `assets/` | 项目资源 |
| `datagen-config-examples/` | 数据生成配置 |
| `locales/` | 16 语言国际化 |

**删除的 CI/CD 工作流** (12 个):
contributor-check, deploy-site, docker-publish, docs-site-checks, history-check, nix, nix-lockfile-fix, osv-scanner, skills-index, supply-chain-audit, upload-to-pypi, uv-lockfile-check

**保留的 CI/CD** (2 个): `tests.yml`, `lint.yml`

**删除的根目录文件**:
- 13 个 RELEASE_v0.*.0.md 发布说明
- `flake.nix`, `flake.lock`, `.envrc`, `MANIFEST.in`, `constraints-termux.txt`, `setup-hermes.sh`
- `batch_runner.py`, `trajectory_compressor.py`, `mini_swe_runner.py`, `toolset_distributions.py`, `mcp_serve.py`

### 4.8 依赖精简

**pyproject.toml 变化**:

| 类别 | 精简前 | 精简后 |
|------|--------|--------|
| 核心依赖 | 16 个包 | 15 个包 (移除 PyJWT) |
| Optional extras | 25 个组 | 4 个组 (dev, cli, mcp, web) |
| Provider extras | anthropic, bedrock, azure-identity 等 | 无 |
| 平台 extras | messaging, slack, matrix, dingtalk, feishu 等 | 无 |
| 功能 extras | exa, firecrawl, fal, edge-tts, voice 等 | 无 |
| 打包 extras | termux, google, youtube | 无 |

**保留的核心依赖**:
openai, python-dotenv, fire, httpx, rich, tenacity, pyyaml, ruamel.yaml, requests, jinja2, pydantic, prompt_toolkit, croniter, psutil

**移除的依赖**:
PyJWT, anthropic, boto3, azure-identity, exa-py, firecrawl-py, fal-client, edge-tts, elevenlabs, modal, daytona, vercel, python-telegram-bot, discord.py, slack-bolt, mautrix, lark-oapi, dingtalk-stream, faster-whisper, honcho-ai, google-api-python-client 等 40+ 个包

### 4.9 部署配置精简

**Dockerfile 精简**:
- 移除 ui-tui npm 构建
- 移除 messaging extra 的 Python 依赖安装
- 保留 Playwright 浏览器自动化
- 保留 Web Dashboard 构建

**docker-compose.yml 精简**:
- 移除 Teams/Google Chat 环境变量
- 新增 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL` 配置
- 启用 API_SERVER_HOST=0.0.0.0

**.env.example 精简**:
- 从 23KB 的完整环境变量模板精简为仅包含内网相关配置
- 仅保留: OPENAI_API_KEY, OPENAI_BASE_URL, API_SERVER_KEY, API_SERVER_HOST, API_SERVER_PORT

---

## 五、代码量对比

### 5.1 总体对比

| 指标 | 精简前 | 精简后 | 变化 |
|------|--------|--------|------|
| **总源码行数** | ~964,412 | ~710,682 | -26.4% |
| **Python 生产代码** | ~381,511 | ~311,901 | -18.2% |
| **Python 文件数** | 1,775 | 1,484 | -16.4% |
| **Python 测试文件** | 1,168 | 1,067 | -8.6% |
| **Python 测试行数** | 428,280 | 366,781 | -14.4% |
| **TS/TSX/JS 文件** | 415 | 92 | -77.8% |
| **TS/TSX/JS 行数** | 91,038 | 32,000 | -64.8% |
| **Git 文件变更** | - | 1,714 | - |
| **Git 删除行数** | - | 583,175 | - |

### 5.2 模块对比

| 模块 | 精简前 | 精简后 | 变化 |
|------|--------|--------|------|
| 消息平台集成 | 20+ 平台 | 1 (API Server) | -95% |
| LLM Provider 插件 | 31+ | 1 (custom) | -97% |
| Agent 适配器 | 6 个专用 | 0 (仅 chat_completions) | -100% |
| 传输层 | 7 个 | 1 个 | -86% |
| 技能包 | 43 (25+18) | 13 (7+6) | -70% |
| 插件 | 16+ | 9 | -44% |
| 沙箱环境 | 7 种 | 2 种 (local+docker) | -71% |
| CI/CD 工作流 | 14 个 | 2 个 | -86% |
| Optional extras | 25 组 | 4 组 | -84% |

---

## 六、精简后架构

```
┌─────────────────────────────────────────────────┐
│              用户交互层                           │
│  CLI (hermes_cli/) │ Web Dashboard (web/)        │
├─────────────────────────────────────────────────┤
│              网关层                               │
│  API Server — /v1/chat/completions (OpenAI 兼容) │
│  MCP Server — Model Context Protocol (stdio)     │
├─────────────────────────────────────────────────┤
│              Agent 核心层 (完整保留)               │
│  conversation_loop.py — ReAct 对话循环            │
│  prompt_builder.py — 系统提示词构建               │
│  tool_executor.py — 工具调度执行                  │
│  context_compressor.py — 上下文压缩               │
│  memory_manager.py — 会话记忆管理                 │
│  curator.py — 技能自我改进                        │
├─────────────────────────────────────────────────┤
│              工具层                               │
│  terminal / browser / file_ops / web / vision    │
│  code_execution / delegation / kanban / MCP      │
│  skills / approval / send_message                │
├─────────────────────────────────────────────────┤
│              模型传输层                            │
│  transports/chat_completions.py — OpenAI 兼容     │
│  providers/base.py — Provider Profile 抽象        │
│  plugins/model-providers/custom/ — 自定义端点     │
├─────────────────────────────────────────────────┤
│              存储层                               │
│  SQLite state.db — 会话/消息 + FTS5               │
│  SQLite kanban.db — 多 Agent 任务板               │
└─────────────────────────────────────────────────┘
```

---

## 七、安全性分析

### 7.1 已确保的安全措施

| 措施 | 状态 | 说明 |
|------|------|------|
| 工具审批流程 | ✓ 保留 | `tools/approval.py` — 危险操作需人工确认 |
| API Server 认证 | ✓ 保留 | `API_SERVER_KEY` 环境变量保护 |
| Dashboard 认证 | ✓ 保留 | `X-Hermes-Session-Token` + DNS rebinding 防护 |
| 会话隔离 | ✓ 保留 | 每会话独立上下文 |
| 凭据管理 | ✓ 保留 | `agent/credential_pool.py` |
| 无硬编码密钥 | ✓ | 所有密钥通过环境变量注入 |

### 7.2 精简带来的安全提升

| 改进 | 说明 |
|------|------|
| **攻击面减小** | 移除 20+ 外部平台入口，减少潜在攻击向量 |
| **依赖减少** | 移除 40+ 外部包，降低供应链攻击风险 |
| **无 OAuth 流程** | 移除外部 OAuth，消除 token 泄露风险 |
| **无外部 API 调用** | 所有 LLM 调用限于内网，数据不外泄 |
| **代码量减少** | 更少的代码 = 更少的潜在漏洞 |

### 7.3 合规建议

1. 部署前应对精简后的代码进行安全扫描
2. 建议对 LLM 交互内容进行审计日志记录
3. 建议配置 API Server 的访问白名单
4. 建议定期更新核心依赖（openai, pydantic 等）的安全补丁

---

## 八、部署方案

### 8.1 内网部署架构

```
                    ┌──────────────────────────────┐
                    │        银行内网用户            │
                    │  (浏览器 / CLI / API 调用)     │
                    └──────────┬───────────────────┘
                               │
                    ┌──────────▼───────────────────┐
                    │     Hermes Agent (Docker)      │
                    │                                │
                    │  ┌─────────┐  ┌──────────────┐ │
                    │  │ API     │  │ Dashboard    │ │
                    │  │ Server  │  │ :9119        │ │
                    │  │ :8642   │  │ (FastAPI)    │ │
                    │  └────┬────┘  └──────────────┘ │
                    │       │                        │
                    │  ┌────▼────────────────────┐   │
                    │  │  Agent Core Engine       │   │
                    │  │  (对话循环 + 工具 + 记忆)  │   │
                    │  └────┬────────────────────┘   │
                    │       │                        │
                    │  ┌────▼────────────────────┐   │
                    │  │  OpenAI Compat Transport │   │
                    │  └────┬────────────────────┘   │
                    └───────┼────────────────────────┘
                            │
                    ┌───────▼────────────────────────┐
                    │     内网 LLM 服务               │
                    │  (vLLM / TGI / Ollama)          │
                    │  运行开源模型:                   │
                    │  Qwen / DeepSeek / GLM 等       │
                    └────────────────────────────────┘
```

### 8.2 部署步骤

1. **准备 LLM 服务**: 在内网 GPU 服务器部署 vLLM/Ollama，加载开源模型
2. **构建镜像**: `docker compose build`
3. **配置环境**: 复制 `.env.example` 为 `.env`，填入 LLM 端点地址和 API Key
4. **启动服务**: `HERMES_UID=$(id -u) docker compose up -d`
5. **访问 Dashboard**: 浏览器打开 `http://<服务器IP>:9119`
6. **API 调用**: `POST http://<服务器IP>:8642/v1/chat/completions`

### 8.3 配置示例

```yaml
# .env
OPENAI_API_KEY=your-internal-api-key
OPENAI_BASE_URL=http://llm-server:8000/v1
API_SERVER_KEY=your-secure-api-server-key
```

```yaml
# ~/.hermes/config.yaml
model:
  default: qwen-72b-chat
provider:
  name: custom
  base_url: http://llm-server:8000/v1
```

---

## 九、后续扩展建议

### 9.1 短期（1-2 月）

1. **开发银行专用技能** — 创建面向银行岗位的定制技能包（合规检查、风控辅助、报表分析等）
2. **接入内网知识库** — 通过 MCP 工具桥接内部文档系统
3. **用户权限管理** — 基于角色的访问控制，对接行内 LDAP/AD
4. **审计日志增强** — 记录所有 AI 交互到独立的审计系统

### 9.2 中期（3-6 月）

1. **多 Agent 协作** — 利用 Kanban 系统实现岗位间的 Agent 协同
2. **技能市场** — 建立行内技能分享平台
3. **模型评估** — 对比不同开源模型在银行场景的表现
4. **API 网关集成** — 与行内 API 网关对接，提供统一的服务入口

### 9.3 长期

1. **模型微调** — 基于行内数据微调模型，提升领域准确度
2. **多模态支持** — 集成文档 OCR、表格识别等能力
3. **联邦部署** — 多机房多实例的高可用部署方案

---

## 十、风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 开源模型能力不足 | 回答质量低 | 评估多个模型，必要时申请更强 GPU |
| 工具调用不可控 | 安全风险 | 保留 approval.py 审批流程 |
| 依赖版本漏洞 | 安全风险 | 定期更新核心依赖，运行安全扫描 |
| 上下文窗口限制 | 长对话质量下降 | context_compressor.py 自动压缩 |
| 数据合规 | 合规风险 | 所有数据在内网闭环，不外泄 |

---

## 十一、总结

本项目成功将 Hermes Agent 从一个通用型 AI Agent 平台精简为适合银行内网部署的 AI 岗位助手。通过系统性地移除 20+ 外部消息平台、31+ LLM Provider、大量外部服务依赖，精简后代码量减少约 26%，外部依赖减少约 67%，攻击面大幅缩小。

精简后的系统保留了完整的 Agent 核心能力（对话循环、工具调用、记忆管理、技能学习），同时通过 OpenAI 兼容 API 协议无缝对接内网 LLM 服务，通过 Web Dashboard 提供友好的用户交互界面。

代码已推送到 `https://github.com/eddyfu0723/hermes-agent-slim` 的 `slim/bank-intranet` 分支，可随时进行部署测试。
