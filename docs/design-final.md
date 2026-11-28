# sdd-ready：最终共识（v0.2 设计基线）

> **历史文档。** 本文描述 v0.2 设计基线；当前安装的 skill 版本是 **0.3.0**。版本号、模板和 checker 以 `sdd-ready/SKILL.md`、`sdd-ready/references/` 和 `sdd-ready/scripts/sdd_ready_lib/` 为准。
>
> 本文是 2026-11-28 对话后的收敛版本。早期分析见 `docs/design.md`。
> 一句话：**sdd-ready 不生产 SDD 工件，只负责“项目上下文是否足够”和“这个 feature 是否 implementation-ready”。**

## 1. 范围

```text
A. Project readiness
   bootstrap / refresh：读仓库 → 建上下文 → 项目 readiness 报告

B. Feature readiness
   assess：输入 feature/requirement
   → 判断是否 implementation-ready
   → 不 ready 时输出缺失信息列表
   → 用户 review 后，自行决定是否用 A 补上下文

SDD 框架（OpenSpec / Spec Kit / 自研）
   → 负责 requirements / spec / design / tasks / implementation
```

**不做**：

- 不生成 requirements / spec / design / tasks / proposal / OpenSpec 工件；
- 不做 implementation、不提交 PR、不做 PR review packet；
- 不绑定任何 SDD 框架；OpenSpec 只是可选 adapter；
- 不替人做产品、法务、合规、定价决策。

## 2. 两个能力

| | A. Project readiness | B. Feature readiness |
|---|---|---|
| 输入 | 仓库、文档、代码、测试 | 一个 feature/requirement（一句或一段） |
| 输出 | 知识库 + `docs/sdd/READINESS.md` | `docs/sdd/features/<id>/READINESS.md` |
| 核心问题 | 这个项目/域对“大多数新需求”是否足够 ready？ | 这个需求现在是否能进入 implementation？ |
| 是否写项目文档 | 是（A 是唯一写入者） | 否（只读诊断） |
| 人类介入 | 证据穷尽后最多 5 个高影响问题 | 默认非交互，只输出 gap list |

## 3. A：Project readiness

### 3.1 Explore-first, ask-last

1. Inventory：语言、构建、模块、测试、CI、现有文档。
2. 读证据：产品文档、schema/migration、validator、枚举、权限、测试、ADR、API spec、UI/i18n、构建/运行配置。
3. **先起草**：能推断的标 `inferred`，有代码/测试/ADR 证据的标 `verified`。
4. 只有“证据不足 / 证据矛盾 / 仓库里没有的外部事实”才进问题队列。
5. 每个问题必须写：搜过什么、为什么不够、选项、推荐、默认、影响、可逆性。
6. 人只补充事实/决策；排版、归位、交叉引用由 A 完成。
7. 非阻塞 gap 用默认继续；超过 5 个问题写入 `UNKNOWNS.md`，按影响排序，不一次性轰炸。

问题不是 A 的入口，而是 A 穷尽证据后的最后手段。

### 3.2 评分：6 维，0–2

| 维度 | 0 | 1 | 2 |
|---|---|---|---|
| Product | 缺失/矛盾 | 只有 README 或部分目标 | 目标、用户、scope、非目标、约束清楚 |
| Domain | 无规则 | 零散规则/术语 | 规则、invariant、术语、边界情况有证据 |
| Architecture & technical | 无边界 | 目录/部分容器 | 边界、集成、数据、安全、NFR 清楚 |
| Verification | 无验证路径 | 能跑部分测试 | 命令、环境、数据、可观察结果清楚 |
| Retrieval & freshness | 无索引 | 目录/部分锚点 | INDEX 锚点、证据来源、最后验证时间完整 |
| Decision & autonomy | 无决策 | 零散 ADR/未知 | ADR、未决项、AUTONOMY 策略清楚 |

等级：

- L0：任一维度 0；
- L1：全部 ≥1；
- L2：全部 ≥1，且至少 3 维为 2；
- L3：6 维全为 2，3 个未见 feature 校准至少 2/3 READY/READY_WITH_ASSUMPTIONS，**false READY = 0**（零 false READY），无 blocking gap；
- L4：L3 + 可持续 refresh + 校准保持。

默认目标：目标域 L3。低于 L3 不拒绝运行，但 B 应降级并标注 context gaps。

### 3.3 粒度

- 按 bounded context / Maven module 分别评分，不给全仓库一个分数。
- 全局：`PROJECT`、`ARCHITECTURE`、`GLOSSARY`、`DECISIONS`、`QUALITY`。
- 领域：`docs/domain/<context>.md`；小项目可合并为 `DOMAIN.md`。
- Java 项目在 Verification/Architecture 下记录 `Build & runtime`：wrapper、JDK、DB/容器、build/test/run 命令、测试限制。

### 3.4 输出

```text
AGENTS.md
docs/PROJECT.md
docs/DOMAIN.md 或 docs/domain/<context>.md
docs/ARCHITECTURE.md
docs/GLOSSARY.md
docs/DECISIONS.md
docs/QUALITY.md
docs/INDEX.md
docs/sdd/UNKNOWNS.md
docs/sdd/AUTONOMY.md
docs/sdd/READINESS.md
可选：SOURCES.md、STATE.md、manifest.json、refresh-log.md
```

`ARCHITECTURE` / `DECISIONS` 的内容是 L3 必需；文件可合并进 `AGENTS.md` 或单一 decision 文件，checker 的缺失 warning 不代表布局无效。

## 4. B：Feature readiness

### 4.1 只做 assess

- 输入：feature/requirement，一句或一段；可附带已有 requirement/spec 作为表达形式。
- 非交互：不调用提问工具，只输出报告 + gap list + `suggested_next_action`。
- 不生成 SDD 工件；不修改项目文档；不自动触发 A。

### 4.2 评分：5 维，0–2

| 维度 | 0 | 1 | 2 |
|---|---|---|---|
| Requirement clarity | 意图/scope 缺失或矛盾 | 部分清楚，需推断 | 意图、用户、结果、scope、非目标清楚 |
| Domain context | 无相关规则 | 有文档但无代码/测试证据 | 规则/invariant/术语/决策有锚点 |
| Technical context | 无边界/集成信息 | 部分推断 | 架构、集成、数据、安全、NFR 清楚 |
| Verification context | 无验证路径 | 部分命令/环境 | 测试命令、环境、数据、可观察结果清楚 |
| Decision completeness | 有 blocking 未知 | 有非阻塞假设 | 无 blocking 未知，假设显式 |

证据标准：

- 只有自然语言文档 → 1（inferred）；
- 代码/测试/ADR 锚点 → 2（verified）；
- 无证据或矛盾 → 0（blocking）。

### 4.3 状态

- `READY`：5 维全 2，无 blocking gap，无假设；
- `READY_WITH_ASSUMPTIONS`：无 blocking gap，但有非阻塞假设，必须在报告中列出；
- `NOT_READY`：任一维 0，或存在 blocking gap，或无法确定 affected context。

### 4.4 报告

`docs/sdd/features/<feature-id>/READINESS.md`：

```md
# Feature Readiness: <feature>

- Verdict: READY / READY_WITH_ASSUMPTIONS / NOT_READY
- Contexts: <affected contexts>
- Assessed at: <commit/date>

## Scores
| Dimension | Score | Evidence |
|---|---|---|

## Assumptions
| ID | Assumption | Impact | How verified |
|---|---|---|---|

## Gaps
| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|

## Suggested next action
- `bootstrap --scope <context>`
- `refresh --focus docs/DOMAIN.md#<section>`
- or `EXTERNAL`: ask <owner> for <fact>
```

### 4.5 Gap 分类

| 分类 | A 的目标 |
|---|---|
| 意图/用户/scope/非目标 | `docs/PROJECT.md` |
| 业务规则/invariant/术语/边界 | `docs/domain/<context>.md` + `GLOSSARY.md` |
| 架构/集成/数据/安全/NFR | `docs/ARCHITECTURE.md` |
| 验证路径/测试/环境/数据 | `docs/QUALITY.md` |
| 取舍/历史决策 | `docs/DECISIONS.md` |
| 代码入口/锚点 | `docs/INDEX.md` |
| 需要人或外部 owner | `EXTERNAL`（A 不自动补） |

### 4.6 Context 路由

- 用 feature 关键词 + `INDEX`/`GLOSSARY`/领域文档推断 affected contexts。
- 无法确定时列出候选，并判 `NOT_READY`；把“无法确定 affected context”作为 blocking gap。
- 用户可用 `--context <name>` 覆盖。

## 5. A/B 循环

```text
B assess → READINESS.md
  ├─ READY / READY_WITH_ASSUMPTIONS → 交给 SDD 框架
  └─ NOT_READY → 用户 review gaps
        → 用户指定 scope/focus，运行 A bootstrap/refresh
        → 重新 B assess
```

- A 是唯一写项目文档的角色。
- B 只诊断，不自动触发 A；没有 `--from-readiness` 模式。
- A 只增加简单的 `--scope`/`--focus`，不需要理解 B 的报告格式。
- 最多 2 轮 A→B；仍不 ready 就停，输出剩余 gaps。

## 6. 框架无关

- 核心产物是 Markdown 知识库 + readiness 报告；任何 SDD 框架都能读。
- OpenSpec 是第一个可选 adapter：检测到才写/建议 `config.yaml` 的 `context`/`rules`/`operations`；B 完全不感知。
- 不把 OpenSpec 的 proposal/spec/design/tasks 写进 sdd-ready 的核心流程。

## 7. 人类介入

- A：bootstrap 最多 5 个高影响问题；refresh 默认异步 `UNKNOWNS.md`。
- B：默认非交互；只输出 gap list + 建议动作。
- 硬停：不可逆/安全/合规/计费/外部契约；其余假设并记录。
- 人的角色：补充事实/决策、review B 的 gap list；不做文档排版。

## 8. 打包与拆分

先一个 skill，两个模式：

- A：`bootstrap` / `refresh` / `audit`
- B：`assess`

复杂度预算（任一触发就拆成 `sdd-ready` + `sdd-prepare`，共享 context 库/脚本）：

- 宿主硬上限（host load budget）：`SKILL.md` ≤500 行 / ≤5k tokens；下面是内部拆分阈值，两者不是同一预算。
- `SKILL.md` > 300 行或 > 2.5k tokens；
- references > 8；
- A/B 的 references 几乎不重叠；
- 模式选择在 eval 中经常出错；
- 改 A 经常破坏 B；
- 脚本 > 800 行或子命令 > 5。

## 9. 试点与评估

- 第一站：`eclipse-ee4j/cargotracker`（legacy-ish，Jakarta EE，规则藏在聚合/值对象）。
- 对照/第二站：`1chz/realworld-java21-springboot3`（现代 Spring Boot + OpenAPI）。
- 备选：`hotel-booking-system`（领域丰富，Docker + 1 star）；`library`（最佳 doc/code 冲突，但需修 POM）；`petclinic`（干净对照）。
- 每个仓 3 个历史 feature：CRUD+权限 / 业务规则+边界 / 跨模块或集成。
- A 在 feature 实现前的 commit 上 bootstrap；不读该 feature 的 issue/PR。
- B 用 issue 文本 assess；独立 annotator 从 PR diff/讨论生成 reference gap list。
- 指标：verdict 准确率、critical gap recall ≥80%、false gap rate、false READY = 0、time-to-assess、A 补充后 re-assess 成功率。
- 先 1 个仓跑通，再扩第二个；不做 implementation/PR。

## 10. 当前不做

- requirements/spec/design/tasks 生成；
- OpenSpec 写工件、archive、PR；
- PR review packet、diff 预算、branch/PR 模型；
- 外部 Jira/Confluence 集成；
- 自动 post-merge refresh；
- 向量库/embedding；
- 自动改 legacy 代码或生成测试。

## 11. 试点验证（2026-11-28）

Cargo Tracker 第一轮 A/B 试点已完成，详情见 [`docs/pilot-cargo-report.md`](pilot-cargo-report.md)。

- A 产出 12 个文档 + manifest；`check` 0 errors、6 warnings（均为 open blocking unknown）；readiness **L2**（Verification 2，Retrieval/Decision 1）。
- 两个独立审计抽样 44 条 claim，修正了 BR-007/009/015 的过度自信、空的 Itinerary 引用陷阱、origin 双事实源、测试计数、anchor 自证等问题。
- B 对 3 个 novel feature 的 smoke test：1 个 `READY_WITH_ASSUMPTIONS`、2 个 `NOT_READY`；证明 B 能抑制 false READY，也会在真实 gap 上阻塞。
- 试点直接驱动的 skill 优化：Java inventory、domain 文档替代、feature report 校验、code-anchor checker、manifest 排除 feature report、subagent 并行分析、A-generated docs 非独立证据、L3 必须 calibration、baseline commit。
- **历史 calibration 已完成**（4 个 feature，frozen base，plain tree 无 `.git`，A 不看 feature 文本，B 不看 PR diff）：
  - F1 SSE #187：v1 false READY → v4 `NOT_READY`，contract inventory checklist 后 critical recall **90%**（sensitivity 85–100%）；
  - F2 @Pattern #192：`READY_WITH_ASSUMPTIONS`，recall 83%；
  - F3 @PermitAll #222：v1 over-blocking → v2 `READY_WITH_ASSUMPTIONS`，recall 80%；
  - F4 remote Basic auth #15：v1 `NOT_READY` 72% → v2 94.4–100% → v3 final-skill **100%**，0 over-blocking。
  - 最终：4/4 verdict 可辩护、2/4 READY_WITH_ASSUMPTIONS、**0 false READY**、平均 critical recall ~88%。
  - 但**项目 L3 仍不成立**：静态 Product/Verification/Decision 仍为 1；B calibration 通过不等于项目 L3。
  - 详情见 [`docs/historical-calibration-report.md`](historical-calibration-report.md)。
- **运行时证据已补**：`mvnw test` 全量 35/35 通过（JDK 21 + Payara Micro 6.2025.5）；`cargo:run` 后 admin map 返回 200，`POST /rest/handling/reports` 返回 204，同一 SSE 流收到 `ABC123` 从 `IN_PORT` 变为 `ONBOARD_CARRIER`。证据：`docs/sdd/evidence/2026-11-28-runtime-smoke.md`；同时发现 `completionTime` 依赖 JVM locale（Q-017）。
- 远程权限策略样本（Petclinic PR #15 remote Basic auth）已完成 A/B/独立 evaluator：v1 `NOT_READY`、0 false READY、recall 72%，暴露出 activation/authority/scope/debt 分类缺口；0.3.0 的 8-row security gate + ADMIN scope/multi-role/repository parity 修复后 v3 达到 **9/9 = 100% recall、0 false READY、0 over-blocking**，8 个 blocking access-contract gaps + 1 security-debt + 1 verification gap，并显式标出 `PROJECT.md` no-auth non-goal 冲突。

## 12. 下一步

1. 补 F1 的 payload 等价性清单（`locationCode`/`statusCode`、raw `XXXXX`、map dictionary）和 F3 的注解 namespace 检查；这两项已在 `feature-readiness.md` 中加了通用规则，但还缺一次复测。
2. ~~在可启动 Payara 的环境跑 `mvnw test`~~ 已完成：Cargo 35/35，通过 JDK 21 + Payara Micro 6.2025.5；surefire 报告与 runtime smoke 已记录。
3. ~~做一次 UI/SSE 手工 smoke~~ 已完成 HTTP/SSE 部分：admin map 200，REST handling 204，SSE 收到 cargo 更新；浏览器内 marker 渲染仍未目视验证。
4. ~~增加远程权限策略历史样本~~ 已完成：Petclinic PR #15 remote Basic auth；v1 72% / 0 false READY，v3 使用最终 0.3.0 skill 达到 100% recall / 0 over-blocking，补上 activation/authority/ADMIN scope/multi-role/negative-test 缺口。
5. 根据复测结果决定是否扩到 1chz，以及是否触发 A/B 拆分（当前 SKILL 149 行、8 refs，未触发拆分阈值）。
