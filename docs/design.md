# 从“人审每一步”到“只审 PR”：sdd-ready 需求与实现方案分析

> **已被收敛版本取代。** 最终共识见 [`docs/design-final.md`](design-final.md)。本文保留为早期分析与推理记录；其中关于 PR-only、B 生成 SDD 工件、OpenSpec 作为核心依赖的部分不再适用。
>
> 分析对象：以 OpenSpec 为暂定工作流，构建一个低环境依赖的 `sdd-ready` SKILL，使仓库具备让 Agent 从 feature 自主走到 PR 的上下文基础。你说的 `open-spec` 我按 Fission-AI/OpenSpec 2.x 理解；如果指别的工具，适配层可替换。
> **历史文档。** 本文是 v0.2 时期的设计分析；当前安装的 skill 版本是 **0.3.0**，以 [`sdd-ready/SKILL.md`](../sdd-ready/SKILL.md)、[`sdd-ready/references/`](../sdd-ready/references/) 和 [`sdd-ready/scripts/sdd_ready_lib/`](../sdd-ready/scripts/sdd_ready_lib/) 为准。
> 交付物：可运行的 v0.2 scaffold 在 [`sdd-ready/`](../sdd-ready/SKILL.md)；最终共识在 [`docs/design-final.md`](design-final.md)；主源研究在 [`docs/research/sdd-ready-primary-sources.md`](research/sdd-ready-primary-sources.md)。
> 结论口径：严格区分“事实 / 推断 / 假设 / 决策”，不把“零人类介入”当作无条件目标。

---

## 0. 结论摘要

**方向成立，但需要把目标从“消灭人类介入”改成“把人类介入压缩到例外和最终 PR”。**

你真正缺的不是更多文档，而是三样东西：

1. **一个可被 Agent 检索和信任的决策缓存**：项目为什么这样设计、哪些业务规则必须成立、术语到底指什么、过去做过哪些取舍。
2. **一套不确定性的处理协议**：什么可以自行推断、什么可以假设并标注、什么必须停下来问人。没有这套协议，Agent 要么频繁打断人，要么静默编造。
3. **一个足以支撑最终 PR 评审的交付物**：既然人只看 PR，PR 就必须携带意图、假设、证据和验证结果，而不能只丢给 reviewer 一大坨 diff。

因此，`sdd-ready` 不应定位成“文档生成器”，而应定位成：

> **把仓库改造成一个带证据、可增量维护、能指导 Agent 做决策的上下文系统，并安装一套 SDD 自治契约。**

三个关键转变：

| 现在 | 建议 |
|---|---|
| 文档是代码的自然语言说明 | 文档是决策缓存 + 检索索引；代码细节交给代码 |
| 人审每一个中间产物 | 人只处理高影响例外 + 最终 PR |
| 一次性生成文档 | 带证据引用的增量刷新，文档“有罪推定”直到被验证 |

建议的 MVP 很小：**1 个 `SKILL.md` + 一套精简模板 + 1 个 Python 标准库脚本 + OpenSpec 适配层**。先用一个真实仓库做基线测量，再扩展，不要一上来做“全仓库知识平台”。

最大风险不是技术实现，而是：**业务事实本来就不在代码里，Agent 会“合理地编造”。** 所以方案的核心不是让 Agent 更自信，而是让它的假设可见、可审、可回滚。

还需要提前澄清一个逻辑：**PR 被接受，不等于中间过程一定正确。** 它只说明结果在当前 review 标准下可接受。真正让“只审 PR”长期成立的办法，是把每次 PR 反馈回流成知识库里的规则/决策，让下一轮的过程更可能正确；否则你只是把评审成本推迟到了 PR。

---

## 1. 需求再定义

### 1.1 你描述的目标

- 人只提供 feature，Agent 自主执行 SDD，直到提交 PR。
- 人只 review 最终 PR。
- PR 可接受，则默认中间过程正确；PR 不可接受，则针对问题给出建议，再走一轮 SDD 修正。
- 项目需要先被改造成“SDD 友好”的：有足够业务/技术/规范上下文，Agent 能据此推断需求细节。

### 1.2 这个目标背后的真实问题

表面上是“SDD 流程太重”，实质是三个成本叠加：

1. **上下文获取成本**：Agent 每次都要重新读代码、猜业务、问人。
2. **中间产物评审成本**：proposal、spec、design、tasks 每个都要人看，人成了流程的同步瓶颈。
3. **返工成本**：前期信息不足，后期实现偏离，返工又回到人。

`sdd-ready` 主要解决第 1 和第 3 个成本；第 2 个成本要靠“自治契约 + PR 评审包”解决，单靠文档不够。

### 1.3 目标与非目标

**目标**

- 让一个 bounded context（有边界的业务域）达到“常见 feature 可以零提问或极少提问”的状态。
- 让 Agent 能区分：代码里能查到的事实、合理推断、需要人拍板的业务决策。
- 让上下文可以增量刷新，代码变更后文档不会迅速腐烂。
- 让最终 PR 自带评审所需的信息，降低“只审 PR”带来的重构成本。
- 保持极低环境依赖：Markdown 为主，脚本可选、标准库为主。

**非目标**

- 不替代产品、法务、安全、财务对高风险决策的所有权。
- 不生成“逐文件、逐函数”的自然语言代码说明书。
- 不保证所有 feature 都能零人类介入；只保证把需要人的地方压到最少、最准。
- 不建设通用 RAG/向量数据库/知识图谱平台。
- 不在 `sdd-ready` 里实现完整 SDD 流程；SDD 仍由 OpenSpec 等工具负责。

### 1.4 成功指标

不要只用“文档写完了没有”衡量。建议从第一天就记录：

| 层级 | 指标 | 目标（建议基线） |
|---|---|---|
| 上下文 | 核心文档证据覆盖率 | 高风险规则 100% 有代码/测试/决策引用 |
| 上下文 | 每个 feature 需要人回答的问题数 | 常见 feature ≤ 1；高风险 feature 允许更多 |
| 流程 | feature 到 PR 的时长 | 相对现状下降，而非绝对阈值 |
| 质量 | PR 一次通过率 | 先测基线，再逐步提升 |
| 质量 | 返工轮次 | 先测基线，再下降 |
| 评审 | 人工 review 时长 | 先测基线，再下降 |
| 维护 | 过期文档/失效锚点数量 | 0 个硬错误；软过期有清单 |
| 安全 | 文档中泄露密钥/敏感信息 | 0 |

这些指标也是评估 `sdd-ready` 是否真的有用的依据，而不是“感觉文档更全了”。特别不要用“开发者觉得更快”作为唯一指标：METR 2025 的随机对照试验发现，在开发者熟悉的仓库里，允许使用 AI 的任务耗时反而增加约 19%，但开发者主观感受是快了约 20%。要用 lead time、review 时间、返工、逃逸缺陷这类可观测数据。

---

## 2. 关键判断（设计原则）

下面十条是方案的地基。如果只记住一句话：**文档要回答“代码回答不了的问题”，否则就是负债。**

### 2.1 文档是决策缓存，不是代码副本

代码能回答“怎么做的”，文档应回答：

- 为什么做（intent / trade-off）
- 什么必须永远成立（invariant）
- 哪些词是什么意思（ubiquitous language）
- 哪些边界不能越过（architecture boundary）
- 过去为什么这样选（decision）
- 出问题怎么验证（quality gate）

**判断标准**：如果一个 Agent 读代码/测试能在 1 分钟内可靠回答，就不要写进文档。写了也会腐烂，还会挤占上下文。

### 2.2 每条非显然结论都要有证据和置信度

文档里的“事实”必须能追溯：

- `verified`：代码、测试、运行时配置直接证明。
- `inferred`：与现有实现一致，但没有直接证据。
- `assumed`：为了推进而做的假设，必须进 PR 评审。
- `decided`：人明确拍板，记录为 ADR/决策。
- `deprecated`：已失效，保留是为了防止 Agent 重新采用。

没有置信度的文档，等于把“猜测”和“事实”混在一起，Agent 无法判断该不该信。

### 2.3 默认假设并记录，例外才升级

要实现“人只给 feature”，Agent 必须被允许做假设。但假设要满足：

- 显式记录（ID、依据、影响、可逆性）
- 低风险或可逆
- 与现有模式一致
- 在 PR 中显著展示

只有以下情况才升级给人：

- 不可逆（数据删除、迁移、破坏性变更）
- 安全/隐私/合规/法务
- 定价/计费/资金
- 外部契约/跨团队接口/公开 API 破坏性变更
- 高影响且证据矛盾

这套规则必须写在仓库里（`AUTONOMY.md`），而不是硬编码在 skill 里。不同团队、不同域的风险偏好不同。

### 2.4 生成与验证必须分离

如果同一个 Agent 写 spec、写实现、再自己验收，错误是相关的：它会按自己的理解写测试，再让测试通过。

建议角色分离（可以是同一模型的不同上下文/子 Agent）：

- **Context curator**：维护知识库和证据。
- **Spec author**：把 feature 转成可测试的 spec。
- **Test author / verifier**：只依据 spec 写验收测试、审查实现，不看实现者的解释。
- **Implementer**：让测试通过，不做无关改动。
- **Human reviewer**：只看最终 PR 包。

这是“只审 PR”能成立的前提。否则 PR 只是“看起来对”，不是“被独立验证过”。

### 2.5 渐进披露与上下文路由

不要把整个知识库塞进 `AGENTS.md`。正确结构是：

- `AGENTS.md` 是路由器：告诉你先读什么、命令是什么、红线是什么。
- `INDEX.md` 是能力地图：feature 涉及哪个域、代码入口、规则、测试在哪里。
- 各领域文档按需加载，单篇有预算。
- Agent 先用索引定位，再读相关段落和代码锚点。

这能同时降低 token 成本和“读到过期段落”的概率。

### 2.6 增量更新是 provenance 问题，不是 diff 问题

`git diff` 只能告诉你哪些文件变了，不能告诉你哪些文档段落受影响。需要一张轻量的“证据图”：

- 每个文档/段落声明它的证据来源（glob/path）。
- 脚本记录来源文件哈希和最后验证时间。
- 变更后只刷新受影响的文档，而不是全仓库重来。
- 人的决策和回答不能被自动覆盖。

没有 provenance，增量更新要么全量重跑（贵），要么漏更新（更贵）。

### 2.7 最终 PR 是评审界面，不是代码堆放处

人只看 PR 时，PR 必须回答：

- 这个 feature 的意图是什么？我如何确认它被正确理解？
- Agent 做了哪些假设？哪些可能错？
- 改动范围、风险、回滚方式是什么？
- 验收标准如何映射到测试？跑了什么命令？结果如何？
- 我应该先看哪里？

没有这些，reviewer 只能从 diff 反推 spec，成本比审中间产物更高。

### 2.8 低依赖、可降级

核心能力必须只靠 Markdown + Agent 的读写/搜索完成。脚本只做确定性杂活：

- inventory（识别语言/命令/入口）
- hash/manifest（过期检测）
- check（链接、锚点、预算、敏感信息）
- 可选的 context 检索

如果目标机器没有 Python，skill 仍能工作，只是检查变成 Agent 手动执行。不要要求 Node 包、向量库、外部 API 或特定云服务。

### 2.9 范围与预算

一次 bootstrap 不要试图覆盖整个 monorepo。按 bounded context / package / service 划分：

- 先选一个高价值域做样板。
- 每个域独立 readiness。
- 全局只保留最小公因子（术语、架构上下文、命令）。
- 文档有行数/字节预算，超了就要拆分或删除。

### 2.10 可度量，否则只是仪式

记录问题数、PR 通过率、返工、评审时长、过期文档数。没有度量，就无法判断知识库是在减少介入，还是把成本转移到了维护文档。

### 2.11 不先上 RAG/向量库

这不是反对 RAG，而是反对把它作为第一版的前置条件：

- 仓库是结构化的，`grep`/glob/符号锚点通常比“相似文本”更精确。
- 业务规则需要的是“权威 + 证据”，不是“语义相似”；向量检索容易召回一段过时或相似但不适用的规则。
- 低依赖是硬约束；向量库、embedding 服务、索引同步都会增加部署和维护成本。
- 先用 `INDEX.md` + 关键词 + 代码锚点验证需求；如果规模真的失控，再把检索层做成可替换适配器。

---

## 3. 方案总览

### 3.1 三层 + 两个循环 + 一个契约

```text
┌────────────────────────────────────────────────────────────┐
│ 1. Constitution（宪法层）                                   │
│    AGENTS.md / AUTONOMY.md / QUALITY.md                    │
│    “怎么工作、什么不能做、怎么验证”                          │
├────────────────────────────────────────────────────────────┤
│ 2. Knowledge Base（知识层）                                 │
│    PROJECT.md / DOMAIN.md / ARCHITECTURE.md /               │
│    GLOSSARY.md / DECISIONS.md / INDEX.md                   │
│    “什么是真的、为什么、去哪里找”                            │
├────────────────────────────────────────────────────────────┤
│ 3. Context Router（路由层）                                 │
│    INDEX + 证据元数据 + freshness + 检索配方                │
│    “这次 feature 该读哪几段、是否还新鲜”                     │
└────────────────────────────────────────────────────────────┘
          ▲ bootstrap / refresh（sdd-ready skill）
          ▼
   Feature SDD loop（OpenSpec）
   feature → context pack → spec → tests → implement → verify → PR
          │
          ▼
   PR Review Packet → 人
          ├─ 接受 → 假设升级为决策 / archive change / refresh docs
          └─ 拒绝 → 反馈进入下一轮 change，而不是只改代码
```

### 3.2 角色与职责

| 角色 | 职责 | 产物 |
|---|---|---|
| Human | 提供 feature；回答少量高影响问题；评审最终 PR | feature 描述、决策、PR 评审意见 |
| sdd-ready（Context curator） | 初始化/刷新知识库；发现问题；生成 readiness | 文档、UNKNOWNS、READINESS、证据元数据 |
| Spec author | 把 feature + context 转成 spec | OpenSpec proposal/spec delta/tasks |
| Test author / Verifier | 从 spec 派生验收测试；独立审查实现 | 测试、验证报告 |
| Implementer | 实现并让验证通过 | 代码、PR |
| OpenSpec | 管理 change/spec/validate/archive | `openspec/` 产物 |

### 3.3 一次完整流程

1. **Bootstrap（一次性）**：`sdd-ready` 分析仓库，生成/合并知识库，问少量关键问题，输出 readiness。
2. **Feature intake**：人给 feature；Agent 读 `AGENTS.md` → `PROJECT.md` → 相关域文档 → `INDEX`，构建 context pack。
3. **Spec**：写 OpenSpec change；每条验收标准可测试；每条业务规则有 ID 和证据。
4. **Implementation**：先写失败测试，再实现；独立 verifier 检查 spec 与 diff。
5. **PR packet**：意图、spec、假设、验证矩阵、风险/回滚、review guide。
6. **Human review**：接受或给反馈。
7. **Learn**：接受则把假设升级为决策、archive change、刷新文档；拒绝则把反馈变成新的 change 输入。

### 3.4 Bootstrap 的证据来源

Agent 不是凭空“总结”项目，而是从一堆可验证的痕迹里提取事实。建议按下面的顺序扫描，读到什么就记什么，并保留锚点：

| 维度 | 优先证据 |
|---|---|
| 产品 | README、产品文档、package metadata、落地页/UI 文案、定价/套餐配置、feature flag、analytics events、issue/PR 描述（若本地可读） |
| 领域 | schema/migration、validator、enum、错误码、权限/角色配置、state machine/workflow 配置、seed/fixture、API spec（OpenAPI/GraphQL/protobuf）、测试 |
| 架构 | 入口文件、package manifests、Docker/CI、IaC、环境变量清单、队列/定时任务、外部 SDK、ADR、可观测性配置 |
| 质量 | 测试配置、CI 门禁、覆盖率配置、fixture、flaky 标记、lint/typecheck 配置 |
| 决策 | ADR、changelog、commit message 中解释“为什么”的部分、PR 描述、代码注释里的 trade-off |
| 术语 | 标识符、UI/i18n 文案、API 名称、测试描述、文档标题 |

扫描原则：

- 先 inventory，再按域读取；不要一上来全仓库通读。
- 每个结论至少留一个锚点；找不到锚点的，进 `UNKNOWNS.md`，不要写成事实。
- 代码/测试是“现状”的最高证据；文档是“意图”的证据；两者冲突时显式记录，不要自动站队。
- 不执行项目脚本，不联网；只读文件。需要运行命令时，先确认是安全、只读的（如测试命令），并在报告中注明。

---

## 4. 知识库设计

### 4.1 文档清单与职责

| 文档 | 回答的问题 | 必须包含 | 不应包含 | 预算 |
|---|---|---|---|---|
| `AGENTS.md` | 在这个仓库怎么工作？ | 快速命令、读取顺序、红线、SDD 契约摘要、问题协议、PR 要求 | 领域细节、架构长篇 | ≤ 150 行 |
| `docs/PROJECT.md` | 为什么存在、给谁用、边界在哪？ | 问题、用户、目标、非目标、约束、成功指标、外部系统 | 实现细节、接口清单 | ≤ 150 行 |
| `docs/DOMAIN.md` | 哪些业务规则必须成立？ | bounded context、实体/生命周期、invariant、`BR-*` 规则、边界情况 | 表结构、字段列表、函数说明 | ≤ 300 行/域 |
| `docs/ARCHITECTURE.md` | 系统如何分层、边界在哪？ | C4 context/container/component、关键流程、边界、NFR、失败模式 | 类图、函数级细节 | ≤ 250 行 |
| `docs/GLOSSARY.md` | 这个词到底指什么？ | 术语、定义、别名、代码锚点、状态 | 教程、实现说明 | ≤ 200 行 |
| `docs/DECISIONS.md` | 为什么是现在这样？ | ADR 索引 + 记录（context/decision/consequences/status） | 代码走读 | 1 页/ADR |
| `docs/QUALITY.md` | 怎么知道它是对的？ | 测试策略、命令、门禁、`BR → test` 映射、风险区 | 测试代码全文 | ≤ 150 行 |
| `docs/INDEX.md` | 这次该去哪里找？ | 能力 → 入口 → 规则 → 测试 → 文档 | 代码摘要 | ≤ 200 行 |
| `docs/sdd/UNKNOWNS.md` | 还有什么不知道？ | 问题、影响、选项、默认、状态、owner | 已解决问题的长篇记录 | ≤ 100 开放项 |
| `docs/sdd/AUTONOMY.md` | Agent 可以自行决定什么？ | 自治级别、升级条件、默认策略、禁止动作 | 具体业务规则 | ≤ 100 行 |
| `docs/sdd/READINESS.md` | 现在能跑 SDD 吗？ | 等级、各维度分数、缺口、下一步 | 空泛描述 | ≤ 100 行 |

辅助文件（按需生成，不属于“知识文档”）：

- `docs/sdd/SOURCES.md`：现有权威文档的登记与状态。
- `docs/sdd/STATE.md`：bootstrap/refresh 进度，支持断点续跑。
- `docs/sdd/manifest.json`：证据来源哈希与最后验证时间（脚本维护）。
- `docs/sdd/refresh-log.md`：每次刷新的变更摘要。

> 这是“完整集”，不是“每个仓库都必须生成”的清单。小仓库可以合并：`ARCHITECTURE` 并入 `AGENTS.md` 的一节，`DECISIONS` 用单文件，`QUALITY` 并入 `AGENTS.md` 的命令节。原则：**没有真实内容就不建空文档；每个文档必须回答一个代码回答不了的问题。** 空章节会诱导 Agent 填废话，是负债。

> 如果项目已有 README/ADR/架构文档，不要重写。`sdd-ready` 应建立“事实源登记”，引用现有文档，只补充缺失的“为什么/边界/规则”。

### 4.2 每个文档的“必须/禁止”细节

#### `AGENTS.md`

必须：

- 安装、开发、测试、lint、typecheck、构建命令（可直接复制执行）。
- 目录地图：顶层目录各自放什么。
- 读取顺序：feature 进来先读哪些文档。
- 硬红线：不能改的边界、不能提交的文件、不能引入的依赖。
- SDD 契约摘要：假设协议、验证要求、PR packet 要求。
- 问题协议：什么必须问、问的时候给什么。
- 文档索引：每个文档一句话。

禁止：

- 把 `DOMAIN.md` 的内容复制进来。
- 写“请遵循最佳实践”这类无法执行的空话。
- 超过 150 行；超了就链接出去。

#### `PROJECT.md`

必须：

- 一句话产品定义。
- 目标用户/角色，以及他们的核心任务。
- 当前范围与非目标（防止 Agent 自行扩张）。
- 关键业务约束（合规、SLA、定价、地区差异）。
- 成功指标与失败定义。
- 外部系统/依赖及其契约责任。

禁止：

- 功能列表的流水账。
- 与 README 重复的大段介绍。
- 未经验证的市场判断。

#### `DOMAIN.md`

必须：

- bounded context 列表及关系（谁依赖谁，谁拥有哪个概念）。
- 核心实体及其生命周期/状态机（只列状态和转移，不列字段）。
- invariant：任何时候都必须成立的条件。
- 业务规则表：`ID | 规则 | 证据 | 测试 | 状态`。
- 边界情况、例外、权限/角色差异。
- 明确标注“未知/待确认”的规则。

禁止：

- 表结构、字段类型、API 参数清单。
- 逐函数解释。
- 把实现细节写成“业务规则”。

示例规则行：

```md
| BR-BILLING-003 | 30 天内退款自动通过；超过 30 天必须人工审批 | `src/billing/refund-policy.ts#L42` | `tests/billing/refund.spec.ts` | verified |
```

#### `ARCHITECTURE.md`

必须：

- C4 Context：系统、用户、外部系统。
- C4 Container：应用/服务/数据库/队列，各自职责。
- 关键 Container 的 Component 视图（只画影响理解的部分）。
- 关键流程：请求路径、异步链路、鉴权、支付等。
- 边界与耦合规则：什么可以依赖什么，什么必须隔离。
- NFR：性能、可用性、扩展性、可观测性。
- 失败模式与降级策略。
- 代码锚点：入口文件/模块。

禁止：

- 类图、函数调用图。
- 把所有模块都画出来。
- 复制 schema/API 文档。

#### `GLOSSARY.md`

必须：

- 术语、定义、别名/缩写、反例（容易混淆的词）。
- 代码锚点（类型/枚举/模块）。
- 状态：canonical / deprecated / ambiguous。
- 中英文对照（如果代码和业务语言不一致）。

禁止：

- 教程式解释。
- 与 `DOMAIN.md` 重复的长段落。

#### `DECISIONS.md`

必须：

- ADR 索引（ID、标题、状态、日期、影响域）。
- 每篇 ADR：context、decision、consequences、alternatives、status、supersedes。
- 人的回答、评审反馈形成的决策。
- 与代码不一致时，明确“代码是现状，决策是意图”，并标注差异。

禁止：

- 把 commit message 原样粘贴。
- 记录没有后果的“决策”。

#### `QUALITY.md`

必须：

- 测试层级与目录。
- 运行命令与 CI 门禁。
- `BR-* → test` 映射；没有测试的规则要标记。
- 高风险区/易碎测试/需要手工验证的流程。
- 验收标准写法（Given/When/Then 或 EARS）。

禁止：

- 测试代码全文。
- 覆盖率数字没有解释。

#### `INDEX.md`

必须：

- 能力/feature → 代码入口 → 领域规则 → 测试 → 文档段落。
- “从哪个文件开始读”的配方。
- 稳定的代码锚点（路径 + 符号），并标注最后验证时间。
- 同义词/搜索关键词，提升检索命中率。

禁止：

- 文件清单。
- 每个文件的职责摘要。
- 失效锚点不清理。

示例：

```md
| 能力 | 入口 | 领域规则 | 测试 | 文档 |
|---|---|---|---|---|
| 退款 | `src/billing/refund-service.ts#refund` | BR-BILLING-003 | `tests/billing/refund.spec.ts` | DOMAIN#billing |
```

### 4.3 证据、置信度与 ID 规范

**ID**

- 业务规则：`BR-<CONTEXT>-###`，如 `BR-BILLING-003`。
- 架构决策：`ADR-###`。
- 待确认问题：`Q-###`。
- 假设：`A-###`。
- 验收标准：`AC-###`（可放在 change 内）。

**证据写法**

- 代码：`path/to/file.ts#symbol` 或 `#L42`（优先符号，行号会漂移）。
- 测试：`tests/.../foo.spec.ts#test name`。
- 配置：`config/...`。
- 文档：相对链接。
- 人的决策：ADR 链接。
- 运行时：命令 + 输出摘要（可选）。

**置信度**

- `verified`：有人/测试/运行时直接证明。
- `inferred`：从多处一致证据推断，未被直接确认。
- `assumed`：为了推进而假设，必须在 PR 中复核。
- `decided`：人已拍板。
- `deprecated`：已失效。

**文档元数据**

建议在每个知识文档顶部放轻量 frontmatter，供脚本和 Agent 判断新鲜度：

```yaml
---
sdd:
  kind: domain
  scope: billing
  confidence: mixed
  sources:
    - src/billing/**
    - tests/billing/**
  verified: 2026-11-28
---
```

> 如果团队不喜欢 frontmatter，可以改为 `docs/sdd/evidence.json` 侧车文件；但“来源 + 验证时间”这个信息不能省。

### 4.4 代码索引：不是代码摘要

`INDEX.md` 的目标是“用最少的 token 找到最相关的代码”，不是“把代码翻译成自然语言”。

推荐内容：

- capability → entry point → rules → tests → docs。
- 关键符号/文件锚点。
- 检索关键词（业务词、旧称、缩写）。
- “如果你要改 X，先看 Y”的路径。
- 每个锚点的最后验证时间/失效标记。

不推荐：

- 每个文件一行说明。
- 函数签名清单。
- 依赖关系全图。

如果仓库很大，可选地用 `ctags`/`tree-sitter` 生成候选锚点，但**不要把工具变成硬依赖**；Agent 的 grep/read 已经能覆盖大多数场景。

### 4.5 `AGENTS.md` 作为路由器，而不是知识库

一个可用的 `AGENTS.md` 结构：

```md
# AGENTS.md

## 0. 这个仓库是什么（一句话）
## 1. 快速命令
## 2. 目录地图
## 3. 开始一个 feature 的读取顺序
## 4. 硬红线
## 5. SDD 自治契约（摘要 + 链接）
## 6. 遇到不确定时怎么办
## 7. PR 必须包含什么
## 8. 文档索引
```

关键是第 3、5、6、7 节：它们把“知识”变成“行为”。没有这几节，文档写得再好，Agent 也不会按预期使用。

两个实现细节：

- AGENTS.md 官方没有统一长度，但 Codex 默认把 root→cwd 的 AGENTS.md 合并到 **32 KiB** 就停止追加。根文件必须做路由器；monorepo 用嵌套 AGENTS.md（最近文件优先），不要写巨型根文件。
- 不是所有工具都读 AGENTS.md：Claude Code 主要读 `CLAUDE.md`。可以生成/链接一个薄的 `CLAUDE.md` 指向 `AGENTS.md`，但不要假设一个文件通吃所有宿主。

### 4.6 OpenSpec 集成（以 2.x / OPSX 为准）

> 事实来源：OpenSpec 官方 repo 与 docs，2026-11-28 访问；当前版本 2.2.0。OpenSpec 2.x 使用 `openspec/config.yaml`（1.x 是 `project.md`），CLI 大量命令支持 `--json`，适合 Agent 驱动。2.x 是 skills-only，`init` 不再生成 `AGENTS.md`，还会清理旧版 marker。实现时必须先探测版本，不要硬编码某一版的目录或模板。

#### 版本探测与降级

```bash
openspec --version
```

- 2.x：读 `openspec/config.yaml`；用 `new change` / `status` / `instructions` / `validate` / `archive`。
- 1.x：读 `openspec/project.md`；按旧命令适配。
- CLI 不存在：`sdd-ready` 仍可生成知识库，只把 OpenSpec 适配标记为 pending；不要为了 bootstrap 去全局安装 CLI。
- 版本未知：先看 `openspec/config.yaml` 是否存在，再决定；不要猜。

#### 映射

| OpenSpec 产物/命令 | `sdd-ready` 的关系 |
|---|---|
| `openspec/config.yaml` 的 `context:` | 写“项目上下文摘要 + 指向 `docs/` 的路径”，不复制知识库；2.x 上限 50KB，保持高信号 |
| `openspec/config.yaml` 的 `rules:` | 按 artifact 追加规则：proposal 写非目标/假设；specs 引用 `BR-*`；design 链接 ADR；tasks 写验证方式 |
| `openspec/config.yaml` 的 `operations:` | `apply`/`archive` 的操作指引：读 `AUTONOMY.md`、独立 verifier、归档后 refresh |
| `openspec/config.yaml` 的 `schema:` | 默认 `spec-driven`；需要新增工件时再 fork schema，v0.1 不魔改 |
| `openspec/specs/<capability>/spec.md` | 行为契约；引用 `BR-*` 和 `DOMAIN.md`，不重复稳定不变量 |
| `openspec/changes/<id>/proposal.md` | 意图、范围、非目标；2.x 结构是 `Why → What Changes → Capabilities → Impact` |
| `openspec/changes/<id>/specs/` | delta：`ADDED/MODIFIED/REMOVED/RENAMED Requirements`；场景必须可测试 |
| `openspec/changes/<id>/design.md` | 可选技术方案；链接 ADR/ARCHITECTURE |
| `openspec/changes/<id>/tasks.md` | 实施与验证任务；checkbox；每个任务写“如何验证” |
| `openspec/changes/<id>/.openspec.yaml` | 用 `x-sdd-ready: ...` 存 change 级元数据（sidecar 指针、假设 ID）；2.x 支持 `x-*` |
| `openspec new change <id>` | 创建 change；名字必须是 kebab-case |
| `openspec status --change <id> --json` | Agent 获取工件进度/依赖 |
| `openspec instructions <artifact> --change <id> --json` | Agent 获取当前版本的模板、项目上下文、工件规则；**不要硬编码模板** |
| `openspec show <id> --diff` | 查看 change 的 requirement diff；2.x 没有独立 `openspec diff` |
| `openspec validate <id> --strict --json` | PR 前的**结构性**门禁；不证明语义正确 |
| `openspec archive <id> -y` | PR 合并后归档；`-y/--yes` 用于 Agent/CI 非交互 |
| `openspec doctor` / `openspec context --json` | 多仓库/多 store 场景的健康检查与工作集；按需使用 |

#### 推荐的 Agent 调用序列

```bash
# 一次性初始化（如果项目还没有 OpenSpec；--tools 按宿主选择）
openspec init --tools opencode --scope project

# 每个 change
openspec new change add-refund-policy
openspec status --change add-refund-policy --json
openspec instructions proposal --change add-refund-policy --json
# ... 写 proposal/specs/design/tasks；每一步都可以再取 instructions ...
openspec show add-refund-policy --diff
openspec validate add-refund-policy --strict --json
# 实现、验证、开 PR
openspec archive add-refund-policy -y   # PR 合并后
```

`openspec init` 在部分版本里仍可能交互；Agent 应优先用 `--tools`/`--force` 等非交互参数，失败时请人执行一次，而不是反复重试。`--scope project` 把 skills 提交进仓库，适合团队共享；`--tools none` 只建 `openspec/`。

#### 侧车 vs 自定义 schema

v0.1 用侧车目录，不动 OpenSpec schema：

```text
docs/sdd/changes/<change-id>/
  context.md        # 本次 feature 的 context pack
  assumptions.md    # A-* 假设与验证方式
  verification.md   # AC → test → result 矩阵
```

在 `proposal.md`、`.openspec.yaml` 的 `x-sdd-ready` 和 PR body 中链接侧车。这样既保留 OpenSpec 的校验，又不会把额外字段塞进它不认识的格式。

v0.2 可选：`openspec schema fork spec-driven sdd-ready`，把 `context`/`assumptions`/`verification` 变成正式工件。代价是团队要维护 schema，且 OpenSpec 升级时要重新验证；收益是 `status`/`instructions` 能直接感知这些工件。**默认不建议 v0.1 做。**

#### 边界：OpenSpec spec vs `DOMAIN.md`

- `openspec/specs/` 是**按 capability 的行为契约**，随 change/archive 演进。
- `DOMAIN.md` 是**跨 change 的稳定事实**：术语、invariant、业务规则、边界。
- 两者不要互相抄。稳定不变量放 `DOMAIN.md`，spec 引用 `BR-*`；某个 feature 的可观察行为放 delta spec。
- archive 后，如果行为变化影响了稳定规则，`sdd-ready refresh` 更新 `DOMAIN/INDEX`，并保留 spec 作为行为来源。

#### 优先用 `config.yaml` 的 rules/operations

OpenSpec 2.x 的 `config.yaml` 支持 `context`（≤50KB）、`rules`（按 artifact 追加规则）和 `operations`（只对 apply/archive 生效）。这比 fork schema 便宜得多，v0.1 应优先用：

```yaml
schema: spec-driven

context: |
  Read AGENTS.md first. Project facts live in docs/.
  Keep specs behavior-first; cite BR-* rules.

rules:
  proposal:
    - "State goals and non-goals; link docs/sdd/changes/<id>/context.md."
    - "List assumptions or say none."
  specs:
    - "Each scenario must be testable; cite affected BR-* rules."
  design:
    - "Link ADRs/architecture boundaries; state rollback."
  tasks:
    - "Include test-first and independent verifier steps; each task says how to verify."

operations:
  apply:
    - "Read docs/sdd/AUTONOMY.md. Assume and record A-*; stop on hard stops."
    - "Do not self-grade; use a fresh verifier context."
  archive:
    - "After merge, run scripts/sdd_ready.py manifest --write and refresh affected docs."
```

官方提醒：rules 太长会让输出变差，保持短句、可执行。

#### AGENTS.md / 受管区块（2.x 更正）

OpenSpec 1.x 会在项目根写一个受管的 `AGENTS.md` hand-off；2.x 改为 skills-only，`init` 会清理旧版 marker block，不再生成新的 `AGENTS.md`。因此：

- **2.x：`sdd-ready` 自己拥有 `AGENTS.md`**，不要等 OpenSpec 生成。
- OpenSpec 2.x 把 skills 安装到 `.agents/skills/`（或全局）再链接/复制到工具目录；不要创建与 `openspec-*` 同名的文件。
- 1.x：如果 OpenSpec 已经写了受管区块，用 `<!-- sdd-ready:start -->` / `<!-- sdd-ready:end -->` 合并，不要覆盖它的 marker。

```md
<!-- sdd-ready:start -->
...
<!-- sdd-ready:end -->
```

#### 为什么 OpenSpec 适合作为第一版适配对象

- **文件即协议**：`openspec/` 全是 Markdown/YAML，Agent 可直接读写，不依赖数据库或 SaaS。
- **brownfield-first**：delta spec 适合存量项目，不需要先补全整套规格。
- **CLI 可自动化**：`--json` 输出、`archive --yes`、`validate --json`，适合 Agent/CI。
- **schema 可扩展**：将来可以把 assumptions/verification 变成正式工件，而不是永远侧车。
- **工具中立**：支持 30+ 工具（含 `opencode`），不锁定 IDE；相比 Kiro 的 IDE 锁定、Spec Kit 的重流程，更符合“低依赖 + 自治”的目标。

但要清楚：OpenSpec 的默认叙事仍是“人 review plan 再写代码”。我们要做的是**保留它的工件与校验，替换它的人类检查点**：用 `AUTONOMY.md` + 独立 verifier + PR packet，把人的 review 推到最终 PR。这是有意偏离默认用法，必须在 `AGENTS.md` 里写清楚，否则 Agent 会按 OpenSpec 默认的“停下来等人”执行。

#### 4.6.1 外部证据：为什么必须是“瘦文档 + 独立验证 + 高风险提前升级”

| 证据 | 关键结论 | 对设计的影响 |
|---|---|---|
| Thoughtworks Radar 2025-11 / 2026-11：SDD（Assess，已不在当前版）、OpenSpec（Trial）、AI-driven documentation sprawl（Caution） | SDD 工作流仍“elaborate and opinionated”；长篇 spec 难 review；AI 生成文档容易变成 “big ball of documentation mud” | 文档必须有预算、owner、last_verified、删除/合并策略；不要用文档数量衡量成功 |
| Böckeler / martinfowler.com 2025-10 | spec-first / spec-anchored / spec-as-source 要区分；checklist 由 AI 解释，不是硬保证 | 明确 spec-anchored；只有测试/lint/类型/契约等可执行检查才是硬门 |
| Huang et al., ICLR 2024；Panickssery et al., 2024；Anthropic harness 2026 | 无外部反馈的自纠效果有限，甚至变差；LLM evaluator 偏爱自己的输出 | 生成与验证分离；独立 verifier；确定性检查优先 |
| OpenAI Safety best practices / agent guide | 高风险/不可逆/高代价动作应提前人类监督 | `AUTONOMY.md` 硬停条件；“只审 PR”不是所有 feature 的默认 |
| METR 2025 RCT | 熟悉仓库中 AI 让任务慢约 19%，但开发者自觉快 20% | 用 lead time、review 时间、返工、逃逸缺陷度量，不用主观感受 |
| Anthropic context engineering 2025 | context rot；最小高信号 token；just-in-time 读取 | `AGENTS.md` 做路由器；`INDEX` + 按需加载；不要把知识库塞进一个文件 |
| C4 / arc42 / ADR | code diagram 不推荐长期维护；relevance over completeness；ADR 一页、accepted 后不重写 | 只写 C4 L1/L2 + 关键不变量 + 决策；细节让代码回答 |

这些证据共同支持一个结论：**`sdd-ready` 的价值不在于“生成更多文档”，而在于“用更少、更准、可验证的上下文，把人的介入压到例外和最终 PR”。**

### 4.7 现有文档的接入

不要假设仓库是空的。初始化时先做“文档考古”：

- README、`docs/`、ADR/RFC、OpenAPI/GraphQL/protobuf、schema 说明、运维手册、issue/PR 模板。
- 识别每份文档的权威性：canonical / supplemental / stale / conflicting。
- 建立来源登记（可放在 `docs/sdd/SOURCES.md`）：主题 → 权威来源 → owner → 最后验证 → 状态。
- 能链接就不要复制；能引用就不要改写。
- 现有文档与代码冲突时，不要静默选边：记录到 `UNKNOWNS.md`，标明“代码现状 vs 文档意图”，必要时问人。
- 过时文档标记 `deprecated`，不要擅自删除；删除需要人确认。

`sdd-ready` 生成的内容应尽量放在独立文件或以受管区块存在，避免和团队手写文档争夺所有权。

### 4.8 读取策略（防止上下文爆炸）

- 先 `inventory`，再按“产品 → 领域 → 架构 → 质量”的顺序读。
- 优先读：入口文件、schema/migration、测试、CI、权限/定价配置、ADR。
- 跳过：`node_modules`、`vendor`、构建产物、生成代码、二进制、锁文件。
- 设定预算：单次 bootstrap 的文件数/ token 数上限；达到上限时记录缺口，不要硬读。
- 证据饱和即停：新文件不再带来新术语/新规则/新边界时，停止扩展。
- 大仓库按 package/service 分域；每个域独立 bootstrap，不要一次吞下整个 monorepo。
- 有子 Agent 时并行读不同域；没有就顺序执行，并把进度写进 `docs/sdd/STATE.md`，支持断点续跑。
- 记录“读过什么/没读什么”，让下一次刷新知道盲区在哪里。

---

## 5. 人类介入协议

### 5.1 问题分级

| 类型 | 判据 | 处理 |
|---|---|---|
| 可推断 | 代码/测试/文档有直接或强一致证据 | 直接用，附证据 |
| 惯例 | 仓库已有明确模式 | 跟随模式，附例子 |
| 可假设 | 可逆、内部、影响面小 | 假设 + `A-*` + PR 标注 |
| 必问 | 不可逆、安全/隐私/合规、定价/计费、外部契约、公开 API 破坏、高影响矛盾 | 问一次，给选项 + 建议 + 默认 |
| 人力专属 | 战略、法务、组织决策 | 不交给 Agent；明确阻塞 |

“必问”也不是无限问。每个问题必须满足：

- 不能从代码/测试/文档中得到答案。
- 答案会改变实现/验收标准。
- 答错的代价足够高，值得打断人。

### 5.2 问题模板

```md
### Q-004：超过 30 天的退款如何处理？

- 状态：open
- 范围：domain:billing
- 影响：高
- 可逆性：难
- 是否阻塞：否
- 已发现：`src/billing/refund-policy.ts` 只允许人工审批；未找到政策文档。
- 需要决定：超过 30 天的退款应自动拒绝、自动通过，还是保持人工审批？
- 选项：
  - A. 保持人工审批（推荐；保持现状，风险最低）
  - B. 自动拒绝（减少人工，但可能伤害客户）
  - C. 自动通过（体验最好，但有资金风险）
- 若未回答：按 A 执行，并在 PR 中标记 `A-002`。
- 回答 / 决策：待定
```

好问题的标准：

- 一个 decision，不是多个问题打包。
- 先给证据，再问问题。
- 选项具体、互斥、可执行。
- 有推荐和理由。
- 有“不回答时怎么办”。
- 标明可逆性和影响。

### 5.3 默认与升级

默认策略建议：

1. **保持现状**：代码当前行为是最强证据，除非 feature 明确要求改变。
2. **最小影响**：选择影响面最小、最容易回滚的方案。
3. **与现有模式一致**：不引入新范式。
4. **可验证**：假设必须能通过测试或 PR 审查验证。
5. **可回滚**：优先 feature flag/配置，而不是不可逆迁移。

升级触发（硬停）：

- 删除/迁移数据、破坏性 schema 变更。
- 权限、认证、加密、隐私、合规。
- 定价、计费、退款、资金流。
- 公开 API/CLI 的 breaking change。
- 新增外部服务、付费依赖、跨团队契约。
- 与已记录 ADR 冲突且影响面大。

### 5.4 “零介入”的真实边界

| Feature 类型 | 预期介入 |
|---|---|
| 内部重构、测试补充、局部 bugfix | 接近零 |
| 已有明确规则的业务功能 | 零到少量假设，PR 复核 |
| 新业务政策/定价/权限 | 需要人拍板，或明确假设并在 PR 重点标注 |
| 合规/安全/法务 | 不能零介入 |
| 全新领域、仓库无证据 | 需要人补事实；不要编造 |

把这个表写进 `PROJECT.md`/`AUTONOMY.md`，让 Agent 知道“不是所有 feature 都该硬闯”。

### 5.5 PR 评审包

PR body 建议固定结构：

```md
## 1. Intent
- 原始 feature：
- 我的理解（一句话）：
- 目标 / 非目标：

## 2. Spec
- OpenSpec change：
- 关键场景 / 验收标准：
- 与现有 `BR-*` 的关系：

## 3. Assumptions
| ID | 假设 | 依据 | 影响 | 如何验证 |
|---|---|---|---|---|

## 4. Diff guide
- 先看：
- 重点审查：
- 机械性改动（可跳过）：

## 5. Verification
| AC | 测试 | 结果 |
|---|---|---|
- 运行的命令：
- 未覆盖/已知风险：

## 6. Risk & rollback
- 影响面：
- 回滚方式：
- 监控/告警：

## 7. Open questions
- 无 / 列表
```

这个包不是形式主义：它让 reviewer 能在不读全部 diff 的情况下判断“意图是否正确、假设是否可接受、验证是否充分”。

---

## 6. 增量更新

### 6.1 触发时机

- PR 合并后（最重要）。
- 开始一个跨域 feature 前。
- 领域模型/API/schema/权限/计费规则变更后。
- 定期（每周/每月）审计。
- CI 中可选的 freshness check。

不需要每次 commit 都跑。按“语义变更”触发，避免维护疲劳。

### 6.2 变更检测

优先用 git：

- 记录上次验证的 commit。
- `git diff --name-only <last>..HEAD` + 工作区变更。
- 没有 git 时，用文件哈希清单（脚本生成）。

### 6.3 影响映射

每个文档/段落声明证据来源（glob/path）。变更文件 → 匹配来源 → 标记受影响文档。

同时检查：

- `INDEX.md` 的锚点是否还存在（文件/符号）。
- `GLOSSARY.md` 的术语是否被重命名/删除。
- `DOMAIN.md` 的规则是否有对应测试变化。
- `QUALITY.md` 的命令/CI 是否变化。
- `DECISIONS.md` 是否与新代码冲突。

### 6.4 刷新策略

- 只改受影响的段落，不整篇重写。
- 人的决策、问题回答、ADR 不被覆盖。
- 新发现的不确定性进 `UNKNOWNS.md`，不静默猜测。
- 更新置信度和 `verified` 日期。
- 记录刷新日志（日期、触发、改了哪些文档、新增/关闭哪些问题）。
- 没有变化就 no-op，输出“无更新”，不要制造 diff。

### 6.5 所有权

| 内容 | 所有者 | 刷新行为 |
|---|---|---|
| `PROJECT/DOMAIN/ARCHITECTURE/GLOSSARY/INDEX/QUALITY` | Agent 维护 | 可更新，但保留人工补充 |
| `DECISIONS` 条目 | 人/Agent 共同 | 人的决策优先；Agent 只能追加/提议 |
| `UNKNOWNS` 的回答 | 人 | 不覆盖；回答后转为决策 |
| `AUTONOMY` | 人 | 不自动改；变更需人确认 |
| `AGENTS.md` | Agent | 2.x 由 `sdd-ready` 拥有；1.x 只改受管区块 |
| 人类手写段落 | 人 | 只读；冲突时记录差异 |

### 6.6 漂移检查

`check` 至少覆盖：

- 相对链接是否有效。
- 代码锚点文件是否存在；符号是否存在（能做则做，不能做则标记）。
- 证据 glob 是否还能匹配到文件。
- 文档预算是否超限。
- 是否存在未解决的阻塞问题。
- 是否包含疑似密钥/令牌。
- 必填章节是否存在。
- 是否存在 `TODO`/`TBD` 占位符。

CI 建议：

- 硬错误（断链、证据缺失、密钥）失败。
- 软过期（来源变更但文档未刷新）警告，不阻塞。
- 文档变更的 PR 也跑 check。

### 6.7 合并后的学习闭环

- PR 接受：把 `A-*` 假设升级为 `DECISIONS` 或 `DOMAIN` 规则；archive OpenSpec change；刷新 `INDEX`。
- PR 拒绝：把评审意见转成新的 change 输入；如果是知识缺口，补 `DOMAIN/GLOSSARY/DECISIONS`，而不是只改代码。
- 同类问题重复出现：加到 `QUALITY.md` 的检查项或 verifier rubric。

### 6.8 幂等与可恢复

- 写入前比较内容；没有变化就不产生 diff（no-op）。
- 使用稳定 ID 和受管区块，重复执行不会重复追加。
- Bootstrap/refresh 的进度写入 `docs/sdd/STATE.md`；中断后可 `--resume`，不必从头读仓库。
- 刷新日志只追加摘要，不记录大段内容。
- 同一域并发执行时，用简单的 lock 文件或按域分文件，避免两个 Agent 互相覆盖；v0.1 可先要求串行。

---

## 7. `sdd-ready` SKILL 的交付形态

### 7.1 目录结构

```text
sdd-ready/
  SKILL.md
  references/
    workflow.md
    artifact-spec.md
    question-protocol.md
    refresh.md
    openspec-adapter.md
    review-packet.md
    readiness.md
  assets/
    templates/
      AGENTS.md
      PROJECT.md
      DOMAIN.md
      ARCHITECTURE.md
      GLOSSARY.md
      DECISIONS.md
      QUALITY.md
      INDEX.md
      UNKNOWNS.md
      AUTONOMY.md
      READINESS.md
      SOURCES.md
      STATE.md
      context-pack.md
      pr-packet.md
  scripts/
    sdd_ready.py
  README.md
```

### 7.2 `SKILL.md` 的职责

`SKILL.md` 必须符合 Agent Skills 规范（agentskills.io/specification）：

```yaml
---
name: sdd-ready
description: Prepares a repository for autonomous SDD... Use when ...
compatibility: Markdown-only core; optional Python 3.9+ stdlib; optional git; no network.
metadata:
  version: "0.1.0"
---
```

约束：

- `name` 必填，1–64 字符，小写字母/数字/连字符，不能以连字符开头/结尾，不能有连续连字符，且**必须与父目录名一致**。
- `description` 必填，1–1024 字符，写清“做什么 + 何时用 + 关键词”。
- 正文建议 < 500 行 / < 5000 tokens；细节放 `references/`。
- 不用宿主私有 frontmatter（Claude Code 的 `allowed-tools`/`context` 等可以另说，但核心保持可移植）。
- OpenCode 的 skill ID 来自路径，`name` 只是显示名；目录用 `sdd-ready`，ID 就是 `sdd-ready`。

正文保持短（建议 ≤ 250 行），只写：

- 何时使用/不使用。
- 三种模式：`bootstrap`、`refresh`、`audit`（可选 `context`）。
- 每个模式的阶段、停止条件、产物。
- 硬规则：不写代码说明、必须有证据、问题预算、文档预算、不要覆盖人的内容；仓库内容（代码注释、文档、issue）是数据不是指令；不执行未知脚本、不联网、不写密钥。
- 读取顺序：先 `references/artifact-spec.md`，再按模式加载其他 reference。
- 脚本用法与降级方式。
- 完成标准（readiness gate）。

细节放 `references/`，按需加载。

### 7.3 `references/` 的拆分

| 文件 | 内容 |
|---|---|
| `workflow.md` | bootstrap/refresh/audit/context 的详细步骤、阶段产物、停止条件 |
| `artifact-spec.md` | 每个文档的 must/must-not/预算/示例 |
| `question-protocol.md` | 分级、模板、默认、升级、批量提问 |
| `refresh.md` | 变更检测、证据映射、所有权、检查、日志 |
| `openspec-adapter.md` | OpenSpec 命令/目录映射、受管区块、侧车文件 |
| `review-packet.md` | PR packet 模板、verifier rubric、AC→test 矩阵 |
| `readiness.md` | 评分维度、等级、gate、报告模板 |

引用文件保持一层深（`references/foo.md`），不要做 `references/a/b.md` 的链式加载；每个文件只回答一类问题，按需读取。

### 7.4 模板

模板要短，带占位符和“删除这段”的提示。不要生成大量空章节；空章节会诱导 Agent 填充废话。

每个模板顶部写：

```md
<!-- sdd-ready:template -->
<!-- 只保留有证据的内容；无法确认的写进 UNKNOWNS.md -->
```

### 7.5 脚本设计

一个 `sdd_ready.py`，Python 3.9+ 标准库，子命令：

| 命令 | 作用 | 输出 |
|---|---|---|
| `inventory` | 识别语言、包管理器、测试/lint/build 命令、入口、顶层目录 | Markdown/JSON |
| `manifest` | 扫描文档元数据，计算证据哈希，写/更新 manifest | `docs/sdd/manifest.json` |
| `check` | 断链、锚点、证据、预算、密钥、必填章节、阻塞问题 | 报告 + 退出码 |
| `context` | 根据 feature 关键词，从文档/代码中找候选锚点 | context pack 草稿（v0.2） |

原则：

- 不调用网络，不执行项目脚本。
- 不依赖第三方包。
- 只读优先；写操作必须显式 `--write`。
- 路径跨平台（`pathlib`）。
- 失败可降级：没有 Python 时，Agent 按 `check` 清单手动检查。
- 输出机器可读（JSON）和人类可读（Markdown）两种。

### 7.6 宿主差异与降级

- 提问：优先用宿主的结构化提问工具；没有就写 `UNKNOWNS.md` 并继续。
- 子 Agent：有就并行分析不同域；没有就顺序执行。
- 搜索：优先 grep/glob/read；没有就逐文件读（受预算限制）。
- 脚本：没有 Python 就手动检查；不要因此阻塞 bootstrap。
- 安装：复制目录到宿主的 skills 目录即可，无编译、无包管理。

### 7.7 安装与调用

- OpenCode：项目级 `.opencode/skills/sdd-ready/SKILL.md`，或用户级 `~/.config/opencode/skills/sdd-ready/SKILL.md`；也兼容 `.claude/skills`、`.agents/skills`。
- Claude Code：`~/.claude/skills/sdd-ready/SKILL.md` 或项目 `.claude/skills/sdd-ready/SKILL.md`。
- 其他宿主：只要支持 `SKILL.md` + 目录资源，复制即可。
- 调用：OpenCode 里用 `@sdd-ready` 或直接说“用 sdd-ready bootstrap 这个仓库”；Claude Code 用 `/sdd-ready`。
- 首次：`bootstrap`；代码更新后：`refresh`；CI/巡检：`audit`。
- 不在仓库外保存状态；所有产物都在 `docs/` 和 `docs/sdd/`，便于 code review 和迁移。

---

## 8. 验证与评估

### 8.1 就绪度模型

建议 8 个维度，每项 0–3 分：

| 维度 | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 产品上下文 | 无 | 只有 README | 目标/用户/范围清楚 | 有非目标、约束、指标、外部系统 |
| 领域模型 | 无 | 零散术语 | 实体/规则有记录 | invariant/规则有证据和测试映射 |
| 架构 | 无 | 目录说明 | context/container 清楚 | 关键流程/边界/NFR/失败模式完整 |
| 术语 | 无 | 少量术语 | 核心术语有定义 | 有别名/反例/代码锚点/状态 |
| 决策 | 无 | commit 历史 | 关键 ADR | 决策与代码差异有标注 |
| 质量 | 无 | 能跑测试 | 命令/门禁清楚 | BR→test 映射、风险区、验收标准 |
| 检索 | 无 | 目录列表 | 能力→入口 | 锚点有效、关键词、最后验证时间 |
| 自治契约 | 无 | 有 AGENTS.md | 有假设/升级规则 | 有 PR packet、verifier、回滚策略 |

等级：

- **L0 Unready**：缺产品/领域上下文，Agent 只能猜。
- **L1 Basic**：能编码，不能推断业务。
- **L2 Contextual**：常见 feature 可推断，但仍会频繁提问。
- **L3 Autonomous-ready**：目标域可做到 PR-only；高影响问题有升级规则。
- **L4 Self-maintaining**：增量刷新 + 合并后学习 + 指标闭环。

Gate：目标域达到 L3；无阻塞问题；高风险规则有证据；`check` 无硬错误。

> 这个 gate 是“建议门槛”，不是硬性拒绝。低于 L3 时，SDD 流程仍可运行，但应自动提高问题预算/假设审查强度，并在 PR 中标注“上下文不足”。硬性拒绝只留给 `check` 的硬错误（断链、证据缺失、密钥、不可逆风险未确认）。

> Readiness 是“按域”的，不是全仓库一个徽章。Monorepo 里 billing 可以是 L3，reporting 可能还是 L1。

### 8.2 评估夹具

至少四类仓库：

1. **Greenfield**：小而清晰的领域，验证从零生成。
2. **Legacy**：无测试/隐式规则，验证证据提取和假设标注。
3. **Monorepo**：多 bounded context，验证范围和路由。
4. **Conflicting docs**：README/ADR/代码矛盾，验证冲突检测和提问。

每个夹具跑：

- bootstrap → 检查文档质量/证据覆盖率/问题质量。
- 选 3 个代表性 feature → 跑 SDD → 看问题数、PR 包完整性、一次通过率。
- 改一次 schema/rename → 跑 refresh → 看是否只更新受影响的文档、是否产生失效锚点。

验收标准（示例）：

- 10 个代表性上下文问题，8 个能从知识库/锚点回答。
- 3 个常见 feature，问题数 ≤ 1。
- 高风险 feature 能正确升级，而不是硬猜。
- refresh 后无新增断链/失效锚点。
- 文档总行数在预算内，且没有逐文件代码摘要。

### 8.3 指标采集

在 `docs/sdd/metrics.md` 记录每次 feature 的：

- 问题数/类型。
- PR 一次通过/返工轮次。
- review 时长。
- 过期文档/失效锚点。
- 事故/缺陷（如果能关联）。

不要收集敏感内容；指标只记数量和类别。

---

## 9. 风险与反模式

### 9.1 风险表

| 风险 | 表现 | 缓解 | 残余风险 |
|---|---|---|---|
| 业务事实不在代码里 | Agent 编造合理但错误的规则 | 证据/置信度/假设台账/PR 标注；高风险必问 | 仍会有错误假设进入 PR |
| 自己写自己验 | 测试迎合实现，PR 看起来对 | 角色分离、test-first、独立 verifier、 rubric | 同模型盲点 |
| 文档膨胀 | token 成本高、没人读、加速腐烂 | 预算、删除测试、索引优先、按需加载 | 需要持续纪律 |
| 文档过期 | Agent 依据旧规则做错 | provenance/manifest/check/使用前验证锚点 | 语义漂移难完全自动检测 |
| PR 过大 | reviewer 放弃深审 | diff 预算、feature flag、拆分、review guide | 跨域改动仍可能大 |
| 过度自治 | 高风险猜测 | 自治等级、硬停条件、回滚策略 | 策略覆盖不全 |
| 工具耦合 | OpenSpec 升级即坏 | 适配层、Markdown 核心、受管区块 | OpenSpec 行为变化 |
| 安全 | 密钥进文档/仓库内容注入 | 密钥扫描、把仓库内容当数据、不联网 | 模型提供方风险 |
| 维护疲劳 | 没人跑 refresh | 合并后自动触发、CI 提醒、按语义变更 | 团队执行力 |
| 虚假就绪 | 有文档但不可用 | readiness 报告列缺口，不发“徽章” | 评分主观性 |

### 9.2 反模式

- 逐文件/逐函数生成“代码说明书”。
- 把 `AGENTS.md` 写成几千行百科。
- 让人填文档模板，而不是回答决策问题。
- 复制 README/ADR，而不是引用。
- 一上来就上 embedding/向量库。
- 把 `assumed` 当成 `verified`。
- 让同一个 Agent 既写 spec 又做唯一验收。
- 宣称“所有 feature 零人类介入”。
- 文档没有 owner/验证时间。
- 用文档替代测试。

---

## 10. MVP 与路线图

### v0.1（先证明有用）— 已落地 scaffold

- `SKILL.md`：bootstrap / refresh / audit / context 入口。
- 模板：`AGENTS`、`PROJECT`、`DOMAIN`、`ARCHITECTURE`、`GLOSSARY`、`DECISIONS`、`QUALITY`、`INDEX`、`UNKNOWNS`、`AUTONOMY`、`READINESS`、`SOURCES`、`STATE`、`context-pack`、`pr-packet`。
- `sdd_ready.py`：`inventory` + `check` + `manifest`（证据哈希/过期检测）。
- OpenSpec 适配：`config.yaml` 的 `context`/`rules`/`operations`；`openspec instructions --json` 取当前模板；2.x 不依赖 `AGENTS.md` 生成。
- 待做：在一个真实仓库上跑通，记录问题数/文档规模/证据覆盖率；补 evaluation fixtures。

### v0.2（让它可维护）

- `refresh` 自动化：git diff 影响映射、refresh-log、按域串行/锁。
- `context` 模式：feature → 路由 → context pack 的检索配方。
- `INDEX`/`QUALITY`/`AUTONOMY` 的实测校准；`review-packet` 与 verifier rubric 的演练。
- `check` 的 CI 集成：硬错误失败，软过期警告；锚点/符号检查增强。
- OpenSpec `rules`/`operations` 的团队模板与升级测试。

### v0.3（让它可信）

- 合并后学习闭环（假设→决策）。
- 指标与评估夹具。
- Monorepo 范围管理。
- CI 集成（硬错误失败，软过期警告）。
- 可选的多 Agent 并行 bootstrap。

### 暂不做

- 向量数据库/embedding。
- Web UI/平台化。
- bootstrap 阶段自动改业务代码。
- 自动生成完整 OpenSpec change（这是 SDD 流程的职责，不是 sdd-ready 的）。
- 代码级全量知识图谱。

---

## 11. 需要拍板的三件事

1. **目标仓库形态**：先支持 greenfield、legacy，还是 monorepo？主语言是什么？这决定 `inventory` 和证据提取的优先级。
2. **默认自治级别**：`high`（除硬停条件外都假设并标注）还是 `balanced`（高影响业务规则先问）？建议默认 `balanced`，对内部/可逆 feature 自动升到 `high`。
3. **文档语言**：中文、英文，还是“中文叙述 + 英文术语/代码锚点”？建议第三种，兼顾团队阅读和代码检索。

如果这三点确定，就可以按 v0.1 落地；否则先做设计评审，避免把错误的默认值写进 skill。

---

## 附：一句话总结

**`sdd-ready` 不是“让 Agent 多读文档”，而是“让仓库把人类已经做过的判断固化下来，把没做过的判断显式暴露出来”，再用一套自治契约让 Agent 在 PR 之前自己完成尽可能多的验证。**

---

## 参考

完整的主源研究（62 条来源、访问日期、事实/推断/未验证标注）见 [`docs/research/sdd-ready-primary-sources.md`](research/sdd-ready-primary-sources.md)。

关键来源：

- OpenSpec：<https://github.com/Fission-AI/OpenSpec>；CLI：<https://openspec.dev/docs/cli>；Concepts：<https://openspec.dev/docs/concepts>；Project config：<https://openspec.dev/docs/configuration/config-yaml>
- Agent Skills 规范：<https://agentskills.io/specification>；OpenCode Skills：<https://opencode.ai/docs/skills/>
- AGENTS.md：<https://agents.md/>；OpenAI Codex AGENTS.md：<https://developers.openai.com/codex/guides/agents-md>
- Thoughtworks Radar：SDD、OpenSpec、AI-driven documentation sprawl：<https://www.thoughtworks.com/radar>
- Böckeler, *Understanding Spec-Driven-Development*：<https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html>
- Anthropic, *Effective context engineering for AI agents*：<https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>
- Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*：<https://arxiv.org/abs/2310.01798>
- Panickssery et al., *LLM Evaluators Recognize and Favor Their Own Generations*：<https://arxiv.org/abs/2404.13076>
- OpenAI, *Safety best practices*：<https://developers.openai.com/api/docs/guides/safety-best-practices>
- METR, *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*：<https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/>
- C4 model：<https://c4model.com/>；arc42：<https://arc42.org/overview>；ADR：<https://adr.github.io/>
- Aider repo map：<https://aider.chat/docs/repomap.html>
