# Paperclip 项目分析（paperclipai/paperclip）

> **一句话定位**：Paperclip 是一个开源（MIT）的 AI agent 组织管理平台——它自己不做 agent，而是把各种第三方 agent（Claude Code、Codex、Cursor、Gemini CLI、OpenClaw……）编排成一家可以运营的"公司"：组织架构、任务、目标、预算、审批、审计一体化的**控制平面**。
> 官方口号：*"If OpenClaw is an employee, Paperclip is the company."*（如果 OpenClaw 是员工，Paperclip 就是公司。）
>
> **数据说明**：本文数据（star 数、commit 数、目录结构、语言构成等）通过 GitHub API 与官网获取于 **2026-10-17**。项目迭代极快（周更发版），数据时效性有限。未能核实的信息均明确标注"未核实"。

---

## TL;DR

| 维度 | 结论 |
|---|---|
| 项目性质 | 自托管优先的 AI agent「公司运营系统」：Node.js/TypeScript 服务器 + React UI + Rust 本地 runner |
| 热度 | ★ 103,238 / fork 17,271（2026-10-17）；仓库 2026-03-02 创建，约 7 个半月达成，增速极罕见 |
| 成熟度 | 工程化程度远超同期开源项目：5,300+ commits、2,700+ merged PR（官方自述）、calver 周更发版、Storybook 视觉基线 + Playwright e2e + 大量 smoke 测试 |
| 商业模式 | 开源自托管免费；Paperclip Cloud（托管版）waitlist 中，商业化未落地；融资信息未查到（未核实） |
| 适合谁 | 同时管理多个异构 agent、需要预算/审批/组织化治理的"agent 经营者"；单人单 agent 场景明显偏重 |
| 主要风险 | 项目极年轻、API 与架构仍会剧变；自治 agent 的安全与治理责任重；open issues+PR 约 6,065 条，跟随成本高；商业模式未验证 |

---

## 1. 项目是什么

Paperclip 是 [Paperclip Labs, Inc.](https://paperclip.ing) 开源的 agent 编排应用（仓库 [paperclipai/paperclip](https://github.com/paperclipai/paperclip)），自我定位为 *"The open-source app everyone uses to manage agents at work"*。

它看起来是一个任务管理器，底层实际是：**组织架构（org chart）、预算、治理（governance）、目标对齐、agent 协调机制**。README 给出的使用叙事是：

| 步骤 | 例子 |
|---|---|
| 01 定义目标 | "把 AI 笔记应用做到 $1M MRR" |
| 02 招聘团队 | CEO、CTO、工程师、设计师、营销——任意 bot、任意 provider |
| 03 审批并运行 | 审核策略、设预算、按 Go，从仪表盘监控 |

核心主张是**"管理业务目标，而不是管理 pull request"**——任务是工单制、会话线程化、跨重启持久；上下文从任务→项目→公司目标逐层流动，agent 永远知道"做什么"和"为什么"。

### 它明确"不是什么"（README 原文归纳）

- **不是 chatbot**：对话附着在任务、计划、决策与产出物上
- **不是 agent 框架**：不教你怎么造 agent，只管怎么运营一家由 agent 组成的公司
- **不是工作流构建器**：例程与流水线运行在有角色、目标、预算、治理的组织之内
- **不是 prompt 管理器**：agent 自带提示词、模型与运行时，Paperclip 管理它们工作的组织

---

## 2. 背景与团队

- **维护方**：Paperclip Labs, Inc.（官网 [paperclip.ing](https://paperclip.ing)），MIT 协议开源。
- **与 OpenClaw 的关系**：OpenClaw（原 Clawdbot/Moltbot 生态）是单一自主 agent；Paperclip 定位为其上层的组织层，内置 `openclaw-gateway` adapter 可直接"雇佣"OpenClaw 实例。
- **自举（dogfooding）主张**：官网 About 页称 *"Much of Paperclip — including parts of this website — is planned, built, reviewed, and shipped by a company of Paperclip agents, with humans setting direction and approving what goes out the door."*（产品大部分由它自己编排的 agent 公司开发，人类只定方向和把关。）仓库根目录同时存在 `.claude`、`.codex`、`.devin`、`.agents`、`.greptile` 等 agent 配置目录，与此互相印证。
- **融资信息**：公开渠道未查到（未核实）；官网在招聘（talent@paperclip.ing）。

---

## 3. 核心理念：四大支柱

README 提出"一个 AI agent 组织要真正产出，四件事必须成立"，产品即按此划分：

| 支柱 | 面向人群 | 覆盖内容 |
|---|---|---|
| **Agentic Task Manager**（意图声明→agent 干活→人验收） | 所有人 | 任务、审批与评审门；主动型 agent 同事；可审计的例程与工作流；通过 diff/截图/测试验收 |
| **Org Chart for Agents**（人类+agent 混合组织架构） | 管理者 | 角色与汇报线、职责与委派、治理（谁能做什么）、scoped secrets、公司边界、连接权限与责任人归属 |
| **Agent Employee Training**（设计、训练、评估 AI 员工） | 赋能者 | Skill Studio 与组织级共享技能、evals 与保存的测试运行、主动学习闭环、agent 绩效评审、技能版本历史与回滚 |
| **Agentic OS**（让工作跑起来的基础设施） | IT/平台 | 跨 provider 运行时（任意模型、任意 agent）、沙箱/集成/MCP 服务器、SSO/GRC/RBAC/成本控制、数据隐私与内部 trace、运行历史 |

---

## 4. 核心功能盘点

- **Bring Your Own Agent**：*"If it can receive a heartbeat, it's hired."* 支持自定义进程、HTTP 端点与外部 adapter 插件包。
- **Heartbeats（心跳）**：agent 被分配的工作、跟进消息或定时计划唤醒；委派沿组织架构上下流动。不是常驻进程，而是"唤醒干活"模型。
- **Goal Alignment**：任务/项目链接到组织目标，执行时携带目标祖先链。
- **原子任务签出（Atomic task checkout）**：单一 assignee + 执行锁，防止多个运行竞争同一任务（这是它区别于"把 agent 指向 Asana"的核心工程细节之一）。
- **成本控制**：公司/agent/项目三级预算，阈值告警、硬停（hard stop）；按公司、agent、项目、目标、issue、provider、model 多维记 token 与费用。
- **治理与审批**：评审/审批阶段、批准雇佣、暂停/改派/终止；配置变更带版本可回滚；任务评审与工具网关调用审批是两套独立门。
- **多组织（Multi-Org）**：一个部署跑多家"公司"，数据与权限按公司隔离。
- **Skills & Skill Studio**：安装/编写共享技能、保存测试输入、版本历史与恢复。
- **Routines**：cron/webhook/API 触发的周期任务，每次运行生成受跟踪的 task。
- **Artifacts & Work Products**：agent 产出物一等公民，支持预览与文档内锚点评论。
- **Ready-Made Teams**：整建制团队模板（角色+技能+项目+例程）一键安装。
- **Apps & Connections（MCP 工具网关）**：连接 GitHub/Notion/Railway 或自建 MCP server；网关动作三态：Allowed / Ask first / Off。
- **共享 agent、个人身份**：共享 agent 执行 Git/GitHub 操作时可解析为"下指令的那个人"的 GitHub 身份（可审计的委托链）。
- **实验性**：Agent Chat（含 CEO Chat，默认关闭）、chat/email connectors（Slack/Discord/Telegram/AgentMail）。

---

## 5. 技术架构

### 5.1 总体形态

```
Node.js/TS 控制平面服务器（含内嵌 PostgreSQL）
        ▲
React UI（桌面/移动响应式）── HTTP/WS
        ▲
心跳执行引擎（DB 支撑的唤醒队列 + 预算检查 + 秘密注入 + 技能加载）
        ▲
Adapter 层（Claude Code / Codex / Cursor / Gemini / Grok / Kimi / OpenCode / Pi /
            Hermes / OpenClaw / 任意进程 / HTTP webhook bot / 外部 adapter 插件）
```

README 强调它是 **"a full control plane, not a wrapper"**：服务器内置 12 个子系统——Identity & Access、Work & Tasks、Heartbeat Execution、Governance & Approvals、Org Chart & Agents、Workspaces & Runtime、Plugins、Budget & Costs、Routines & Schedules、Secrets & Storage、Activity & Events、Company Portability。

### 5.2 Monorepo 结构（pnpm workspace）

| 目录 | 内容 |
|---|---|
| `server/` | 主服务器（TS，规模最大） |
| `ui/` | React UI（Vite + Tailwind v4 + shadcn + Storybook，约 277 个 feature 组件） |
| `cli/` | `paperclipai` npm CLI（onboard / test-drive / configure） |
| `packages/adapters/` | 12 个 adapter：claude-local、codex-local、cursor-local、cursor-cloud、gemini-local、grok-local、kimi-local、opencode-local、pi-local、hermes、hermes-gateway、openclaw-gateway |
| `packages/` | db、mcp-server、paperclip-runner（Rust 原生 runner）、plugins、skills-catalog、teams-catalog、shared、eval-kernel、tailscale-https-broker 等 13 个包 |
| `integrations/`、`skills/`、`evals/`、`tests/`、`docs/` | 集成、技能、评测与测试、Mintlify 文档 |

### 5.3 技术栈要点

- **运行时**：Node.js ≥ 24.11，pnpm 9.15；TypeScript ^7.0.2（已上 TS 7 新线）
- **UI**：React 19.2、Tailwind v4（无 tailwind 配置文件，design token 全部集中在 `ui/src/index.css` CSS 变量，`@theme` 消费）、shadcn 语义层、Vite、Storybook 视觉回归基线
- **数据库**：内嵌 PostgreSQL（embedded-postgres 18.1 beta，生产可外接自备 Postgres）
- **原生 runner**：Rust（约 3.1MB 源码，自托管默认启用）
- **agent 接入协议**：ACP（Agent Client Protocol）——`@agentclientprotocol/claude-agent-acp@0.73.0`（内嵌 claude-agent-sdk 0.3.286）、`codex-acp@1.6.2`（内嵌 @openai/codex 0.160.0）、acpx；且对上游 ACP/chat-adapter 包打了 **13 个补丁**，可见集成深度
- **可观测性**：OpenTelemetry（opt-in，traces）与 Sentry（opt-in）；匿名使用遥测**默认开启**（`PAPERCLIP_TELEMETRY_DISABLED=1` / `DO_NOT_TRACK=1` 可关）
- **部署**：`npx paperclipai onboard`（默认本机 loopback 信任模式）、`--bind lan/tailnet` 认证模式、Docker；`test-drive` 提供一次性隔离试用实例
- **语言构成**（GitHub API，2026-10-17）：TypeScript ≈103.7MB 绝对主导，Rust 3.15MB，JavaScript 3.3MB，其余为 PLpgSQL/Shell/Python/CSS

### 5.4 工程化质量（值得注意的信号）

- 5,334 commits（API 分页统计）、2,700+ merged PR（官方自述）、100+ 贡献者（首页已满页）
- calver 版本（如 v2026.1012.0），约每周一个 release；最新 commit 与数据获取同日（活跃度极高）
- 测试矩阵庞大：Vitest 单测、Playwright 多套 e2e（多用户认证、公司上下文、release smoke、runner e2e）、Storybook 视觉快照基线、Hermes/OpenClaw smoke 脚本、lifecycle baseline
- 工程纪律脚本化：`check:tokens`（UI 禁止硬编码色值/间距）、`check:module-boundaries`、`check:no-git-push`、codemod 脚本入库
- `DESIGN.md` 是一份罕见的"agent 可执行"的设计系统宪法：单 token 来源、每物一说、状态系统化、机器值等宽化，并明确"必须能通过改指令（edit tokens + run checks）来改系统"

---

## 6. Agent 接入与生态

- **Harness 矩阵**：12 个内置 adapter 覆盖当前主流 coding/通用 agent（Anthropic、OpenAI、Cursor、Google、xAI、Moonshot、OpenCode、Pi、Hermes、OpenClaw），另有进程/HTTP 自定义通道与外部 adapter 插件机制（`adapter-plugin.md`）。
- **沙箱/云端执行**：E2B、Cloudflare、Daytona、Modal、Novita、自托管 Kubernetes（roadmap 已 ✅）。
- **MCP**：一等公民——自带 `mcp-server` 包 + 受治理的 MCP Tool Gateway（公司边界、审批门、动作归属）。
- **记忆/知识（实验 🟡）**：Mem0、Zep、Supermemory、Cognee、Honcho 连接器 + LLM Wiki 插件。
- **技能生态**：`skills/` 与 `skills-releases/` 目录、Skill Studio/Store；社区有 [awesome-paperclip](https://github.com/gsxdsm/awesome-paperclip)。

---

## 7. 社区与热度数据（2026-10-17，GitHub API）

| 指标 | 数值 | 备注 |
|---|---|---|
| Stars | **103,238** | 2026-03-02 创建 → 约 7.5 个月，增速处于 GitHub 历史第一梯队 |
| Forks | 17,271 | |
| Watchers | 472 | |
| Open issues+PR | 6,065 | 需求涌入量大，也是维护压力信号 |
| Commits | 5,334 | 最新 commit 与数据获取同日 |
| 贡献者 | ≥100（API 首页满页） | 近期活跃提交者如 Devin Foley |
| Merged PR | 2,700+（官方自述） | README FAQ 首条即回应"是不是 slop"的质疑 |
| 发版 | calver 周更 | 最新 v2026.1012.0（2026-10-12） |
| 渠道 | Discord + X(@papercliping) + Discussions | 文档站 docs.paperclip.ing（Mintlify） |

> 判断：这个热度有两层来源——(1) 踩中"多 agent 协调失控"（README 原话：*开 20 个 Claude Code 终端*）的真实痛点；(2) 与 OpenClaw 生态共振（互为员工/公司）。star 曲线斜率罕见，但_issues 数与 star 数比例（约 6%）也说明真实使用反馈极多，不是纯空转热度。

---

## 8. 商业模式

- **现状**：MIT 开源 + 自托管，完全免费，无账号要求；官网上线 **Paperclip Cloud waitlist**（托管版）。
- **可推断的路径**：本地优先获客 → Cloud 托管订阅变现（roadmap 中 Cloud deployments 为 🟡，已有多租户隔离、公司级 JWT、导入导出等基础设施）。
- **对照**：roadmap 明示"本地优先仍然重要"，商业化尚未真正开始；融资信息未查到（未核实）。
- **团队规模**：官网自述"small team"，在招人。

---

## 9. 竞品对比与差异化

| 对比对象 | 关系 | 差异 |
|---|---|---|
| Claude Code / Codex / OpenClaw | **被它编排**（下游） | Paperclip *使用*这些 agent；提供组织、预算、治理与问责 |
| Asana / Trello / Linear | 通用 PM 工具 | 通用工具不懂 agent：无原子任务签出、会话恢复、成本硬停、工具审批。BYO ticket system（Asana/Linear/Jira 作为入口）在路线图（⚪） |
| LangGraph / AutoGen / CrewAI 类框架 | agent 构建框架 | 框架教你**造** agent；Paperclip 管理 agent 的**组织**——控制平面 vs SDK，基本正交 |
| 各家 IDE agent 面板 / DevIN 类托管 | 单 agent 会话管理 | Paperclip 管多 agent、多 harness、跨"公司"的长期运行状态 |

**真正的差异化**是把"公司机制"本身作为编排原语：org chart、预算硬停、审批门、责任人归属（responsible-user attribution 沿委派链传播）、公司边界隔离、组织模板导入导出。同类项目多在"任务分发"层面止步，Paperclip 在"治理与问责"层面做得最完整。

---

## 10. 风险与局限

1. **极年轻 + 快速漂移**：仓库仅 7 个半月，roadmap 自述"directional, not promised"；TS 7 / Node 24 / 内嵌 Postgres beta 等激进依赖选择，跟进成本高。
2. **自治 agent 的安全责任重**：系统能让 agent 花真钱、动真仓库。虽有 secrets 管控、工具三态、审批门、Superagent 安全扫描徽章、SECURITY.md，但自托管模式下错误配置的后果由用户承担。
3. **治理模型依赖配置正确**：预算硬停基于已上报花费，官方明确 in-flight 工作可能延迟停止生效——不是硬实时保证。
4. **open issues+PR ≈ 6,065**：反馈量大意味着 bug 积压与版本噪音；非核心功能（Agent Chat、chat connectors）仍是实验态。
5. **商业模式未验证**：Cloud 未上线、融资未公开（未核实），长期投入持续性有待观察。
6. **对轻量用户过重**：为"运营一家 agent 公司"设计；单人、单 agent、偶发任务场景，一个 Claude Code 订阅 + 简单脚本更经济。
7. **遥测默认开启**：虽匿名且易关，但对隐私敏感的自托管用户是个默认值争议点。

---

## 11. 值得借鉴的思考（结合本仓库主题：企业 AI 转型的第一性原理）

> 本仓库（SocratesAI）以苏格拉底式追问探讨企业 AI 转型与产业智能化的第一性原理。Paperclip 是一个难得的"组织论"工程样本，至少有四点可以直接进入我们的分析框架：

1. **组织是 AI 时代的一等工程对象。** Paperclip 的全部抽象（org chart、预算、审批、目标链、身份归属）都在论证：让 agent 产出靠的不是更强的模型，而是把人类公司几百年的治理机器形式化为软件原语。这回应了转型讨论中最容易被跳过的问题——"AI 进来后，组织的哪些部件必须先数字化/形式化"。
2. **自治与治理必须同构共生。** 它没有把"审批/预算/审计"做成事后插件，而是做进心跳执行引擎本身（唤醒前查预算、完成前过评审门）。对应第一性追问：自主性的边界不是策略文档，而是执行路径上的硬约束。
3. **"员工-公司"分层可能是 agent 生态的稳态结构。** 单体 agent（OpenClaw/Claude Code）负责干活，控制平面负责组织——这一分层与人类经济史同构，可作为判断各类 agent 产品位置的坐标系。
4. **AI 组织的自举是可验证的**。它用自己管理自己的开发（About 页主张 + 仓库内多 agent 配置目录），把"AI 公司"从叙事变成了可运行的事实——企业转型者可以把它当作一个可参观的"未来组织标本"，而非纯概念。

---

## 附录：数据来源

| 来源 | 内容 |
|---|---|
| GitHub API `repos/paperclipai/paperclip` | star/fork/issue/创建时间/license/topics（2026-10-17） |
| GitHub API `contents/` + raw | README.md、ROADMAP.md、DESIGN.md、package.json、目录清单 |
| GitHub API `releases` / `commits` / `languages` / `contributors` | 发版节奏、commit 数、语言构成、贡献者 |
| [paperclip.ing/about](https://paperclip.ing/about/) | 公司定位、dogfooding 主张、招聘 |
| Web 搜索 | OpenClaw 关系与公开讨论（融资信息未查到，标注未核实） |

*分析生成：2026-10-17（Claude Code）；所有第三方数据以标注日期为准。*
