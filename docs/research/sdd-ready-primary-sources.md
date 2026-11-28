# SDD-Ready 主源研究

> **研究日期**：2026-11-28。所有 URL 均在此日访问。正文 `[Rn]` 对应文末第 n 条来源。
> **范围**：OpenSpec 2.2.0；GitHub Spec Kit 1.4.5；AWS Kiro specs；Thoughtworks Radar；AGENTS.md 与 OpenAI Codex；Agent Skills 规范与 OpenCode；C4/arc42/ADR/Diátaxis；Aider repo map、ctags、tree-sitter、ast-grep、ripgrep、llms.txt；Anthropic/OpenAI/METR/arXiv。
> **方法**：官方文档、官方仓库、npm registry、release notes、第一方工程博客、标准/规范、同行评审论文；Thoughtworks Radar 与 martinfowler.com 作为署名行业分析单独标注。未用聚合博客替代主源。
> **可信度**：**事实**＝主源明确写出；**推断**＝基于事实的设计推理；**UNVERIFIED**＝未找到可引用主源或只有间接证据。

## 0. 结论先行

**事实**：OpenSpec 2.x 已从 1.x slash-command 迁移为 Agent Skills；核心工件仍是 `proposal.md`、delta `spec.md`、`design.md`、`tasks.md`，但项目上下文从 `openspec/project.md` 迁到 `openspec/config.yaml`；2.x 文档只描述 skills 安装，并会清理旧版写入 `AGENTS.md` 的 marker block。[R1][R7][R14]

**推断**：`sdd-ready` 应以 **OpenSpec 2.x + Agent Skills** 为基线，不生成 1.x 的 `/opsx:*`，也不把 `project.md` 当必选；`AGENTS.md` 由 `sdd-ready` 维护，作为“入口索引/读取顺序/停止条件”。

## 1. OpenSpec

### 1.1 事实

**身份、版本、许可、运行时、安装**

- 仓库 `github.com/Fission-AI/OpenSpec`；文档 `openspec.dev/docs`；仓库内另有 `docs/cli.md`、`docs/concepts.md`。[R1][R4][R61][R62]
- 当前 **v2.2.0**（2026-11-24，release “The /openspec skill router”）；npm `@fission-ai/openspec@2.2.0`；许可证 **MIT**。[R2][R3]
- npm/pnpm/yarn/bun 安装需 **Node.js 22.20.0+**（`engines.node >= 22.20.0`）；官方 standalone 安装（macOS/Linux `curl -fsSL https://openspec.dev/cli/install.sh | sh`，Windows `irm https://openspec.dev/cli/install.ps1 | iex`）不依赖 Node。[R1][R3][R4]
- 常用：`npm install -g @fission-ai/openspec@latest`、`brew install openspec`、`openspec init`；`--scope project` 把 skills 提交进仓库；`--tools claude,cursor` 跳过选择器。[R1][R4][R7]
- 官方哲学：`fluid not rigid`、`iterative not waterfall`、`easy not complex`、`built for brownfield not just greenfield`、`scalable from personal projects to enterprises`；官方称支持 **30+ AI assistants**。[R1]
- 1.x 需 Node `>=20.19.0` 且“always writes a managed `AGENTS.md` hand-off at the project root”；2.x 改为 skills-only、Node 22.20.0。生成物必须带版本探测/迁移路径。[R14][R4]

**工作流与命令**

2.x 默认循环：**explore → propose → review → apply → archive**。`propose` 一次生成 schema 定义的全部规划工件；`apply` 从 `tasks.md` checkbox 继续；`archive` 合并 delta 并把整个 change 文件夹移入 archive。[R5][R8]

| 目的 | 技能 | 关键行为 |
|---|---|---|
| 想清楚 | `openspec-explore` | 只读、不写代码；可捕获成 change 或更新既有 change |
| 出计划 | `openspec-propose` | 创建 `changes/<name>/` 及工件；**到此停止，不写代码** |
| 改计划 | `openspec-update-change` | 逐个工件展示，确认后才写 |
| 实现 | `openspec-apply-change` | 按 `tasks.md` 实现；`- [ ]` → `- [x]`；遇阻暂停询问 |
| 只同步 | `openspec-sync-specs` | delta 合并进 `specs/`，**不归档** |
| 归档 | `openspec-archive-change` | 合并 delta + 移至 `changes/archive/YYYY-MM-DD-<name>/` |
| 校验（可选） | `openspec-verify-change` | 只读报告 Completeness/Correctness/Coherence，不改文件、不归档 |
| 批量/入门（可选） | `openspec-bulk-archive-change`、`openspec-onboard` | 批量归档先 sync；onboard 用一个真实小任务走完整循环 |

CLI：`init`、`update`、`config`、`list`（`--specs` 列 specs）、`show`、`view`、`validate <id> --strict --json`、`archive <id> --yes`、`new change <kebab-id>`、`status --change <id> --json`、`instructions <artifact> --change <id> --json`、`templates`、`schemas`、`schema`（实验性）、`store`/`doctor`/`context`/`workset`（多仓库 beta）、`version`、`install`、`feedback`、`completion`。[R6]

**重要更正**：2.x **没有独立 `openspec diff`**；看 requirement diff 用 `openspec show <change> --diff`。`show` 默认打印 `proposal.md`；`--json`、`--deltas-only`、`--type spec` 用于机器读取。[R6]

**目录布局**（官方 Quickstart/Setup）[R5][R7]：

```text
openspec/
├── config.yaml                  # schema、context、rules、operations 等
├── specs/<capability-path>/spec.md
└── changes/
    ├── <change-name>/
    │   ├── .openspec.yaml       # schema/created/goal/skip_specs；支持 x-* 扩展键
    │   ├── proposal.md
    │   ├── specs/<capability-path>/spec.md   # delta
    │   ├── design.md            # 可选
    │   └── tasks.md
    └── archive/YYYY-MM-DD-<change-name>/
```

- `changes/` 下 change 必须是**直接子目录**，不能套 namespace；`specs/` 下 capability 可嵌套（如 `identity/user-auth`）。[R6]
- 默认 schema `spec-driven` 顺序 `proposal → specs → design → tasks`；`design` 可跳过，`specs` 可在 `.openspec.yaml` 设 `skip_specs: true` 跳过。[R9]

**工件与必需章节**

- `proposal.md`：`## Why` → `## What Changes` → `## Capabilities`（`### New Capabilities`、`### Modified Capabilities`）→ `## Impact`。proposal 必须列至少一个 capability，或显式 `skip_specs: true`，否则 `validate` 拒绝“零 delta” change。[R9]
- Delta `spec.md`：`# Spec Delta` → `## Purpose`（仅新 capability；50+ 字符；archive 会复制进新 main spec）→ `## ADDED Requirements` / `## MODIFIED Requirements` / `## REMOVED Requirements`（各用 `### Requirement: <name>` + `#### Scenario: <name>`，scenario 用 `- **WHEN**` / `- **THEN**`）→ `## RENAMED Requirements`（`FROM:`/`TO:`）。`REMOVED` 必须写 `**Reason**` 和 `**Migration**`。[R9]
- Scenario 必须**恰好 4 个 `#`**；3 个 `#` 或 bullet 会 “fail silently”；必须有 WHEN/GIVEN 触发 + THEN 结果；只有 AND 或纯散文会被 `--strict` 判失败。[R9]
- Requirement 描述（header 到第一个 scenario）≤ **500 字符**；超长在 `--strict` 下失败。`MODIFIED` 必须包含**完整更新后的 requirement 块**，否则 archive 丢细节。[R9]
- Delta 必须放 `specs/<capability>/spec.md`；放 `specs/<capability>.md` 会被 validate/archive 拒绝，因为 archive 不合并它。[R9]
- `design.md`：`## Context` → `## Goals / Non-Goals` → `## Decisions` → `## Risks / Trade-offs`；只在跨服务/模块、新架构模式、新外部依赖、显著数据模型变化、安全/性能/迁移复杂度、或需技术决策消歧时要求。`Open Questions` 只允许“真正可延后、且不会改变 specs/方案/任务拆解”的问题。[R9]
- `tasks.md`：`# Tasks` + 编号分组 `## 1.` + checkbox `- [ ] 1.1 <Task description + how to verify>`。`apply` 只把 checkbox 当进度；`- [x]`/`- [ x]` 算完成，`- [~]`/`- [-]`/`- []` 都算未完成；无 checkbox 的行不计入。每个任务要写“如何验证”。[R9]

**校验（validate）**——结构性校验，不是语义正确性证明[R6]：

- 选项：`--all`、`--changes`、`--specs`、`--archived`、`--strict`、`--type change|spec`、`--json`、`--report full|findings`、`--concurrency <n>`、`--no-interactive`、`--store <id>`。
- 无 name 且无 bulk flag 时交互式选择；**非交互终端 exit 1** 并打印 bulk flags。
- 对 change 跑 archive merge builder 预检；“MODIFIED 目标不存在 / ADDED 冲突”等为 **INFO**，不改变 exit code，即使 `--strict`。
- 0 tasks 的 tasks.md（全是 bullet 没有 checkbox）报 WARNING；`--strict` 下失败。示例：`✗ [ERROR] api/spec.md: ADDED "Rate limiting" must include at least one scenario`。
- `--json` 输出可解析报告；CI 可用 `openspec validate --all --json --no-interactive`。
- 官方：“A clean report does not guarantee that archive will succeed.” 预检不跑 archive 后续 merged-spec validation/retirement checks。

**归档（archive）**[R6]：

- `openspec archive <change> -y`；`-y/--yes` 对所有确认回答 yes（spec 更新、未完成任务、跳过校验）。
- `--skip-specs`：归档但不改主 specs（基础设施/工具/纯文档变更）；`--no-validate`：跳过校验，archive 先要求确认。
- `--json` 需 `--yes` 确认 spec 更新；输出 `archivedAs`、`path`、`specsUpdated`、`totals {added, modified, removed, renamed}`。
- archive **先校验**，失败拒绝；未完成任务只警告不阻塞；整个 change 文件夹移到 `changes/archive/YYYY-MM-DD-<name>/`（已带日期不重复加）；ADDED 追加、MODIFIED 替换、REMOVED 删除、RENAMED 改名。
- `openspec validate --archived` 只检查任务完成度，不校验已应用的 delta。

**项目上下文、约定与自定义**——`openspec/config.yaml`[R10][R11]：

| 字段 | 类型/约束 | 作用 |
|---|---|---|
| `schema` | 必填；`spec-driven` 或项目自定义 | 该项目 change 的工作流 |
| `context` | 字符串，**上限 50KB**；超出忽略并警告 | 注入每个 artifact 的 instructions，以及 apply/archive |
| `rules` | map：artifact ID → 字符串列表 | 给单个 artifact 追加规则；只加不改内置指令 |
| `operations` | map：operation → guidance 列表 | 只对 `apply`、`archive` 生效 |
| `store` | 字符串 | 本 `openspec/` 只有配置无 specs/changes 时，作为 root 后备 |
| `references` | 列表 | 把其他 store 的 specs 索引进 instructions，不内联全文 |
| `skillsScope` | `project` | 记录团队把 skills 放在仓库内 |

- `context` 出现在 `openspec instructions` 的 `<project_context>`；`rules` 出现在对应 artifact 的 `<rules>`。官方：“Keep rules short… verbose rules can make the output worse.” 无效字段逐字段丢弃并警告；非法 YAML 被忽略并警告，**但 `validate` exit 1，便于 CI 捕获**。[R10][R11]
- config 只能加规则，不能改 artifact 存在/顺序/结构；要改必须 fork schema。查找顺序：项目 `openspec/schemas/` → 机器级 `~/.local/share/openspec/schemas`（Windows `%LOCALAPPDATA%\openspec\schemas`）→ 包内置。`schema.yaml` 声明 artifacts/生成文件/模板/依赖/instruction；`templates/` 是骨架。[R12]
- 命令：`openspec schema fork spec-driven`、`schema init <name> --artifacts proposal,tasks`、`schema validate <name>`、`schema which <name>`；schema 命令标注 experimental。Fork 是快照，`openspec update` 不更新它。`changes/<id>/.openspec.yaml` 支持 `x-*` 扩展键，供工具/团队附加元数据。[R12]

**与 AGENTS.md 的关系**

- **事实（1.x）**：`openspec init` “always writes a managed `AGENTS.md` hand-off at the project root”；AGENTS.md-compatible 工具自动读 `openspec/AGENTS.md`；1.x 还生成 `/openspec:proposal` 等命令文件。[R14]
- **事实（2.x）**：`init` 安装 skills 到 `.agents/skills/`（或全局 `~/.agents/skills/`），工具目录放链接/副本；官方 Setup 说 `init` 会移除旧版 `.claude/commands/openspec/` 和 `CLAUDE.md`/`AGENTS.md` 里的 marker block。2.x 文档没有描述“生成新的 AGENTS.md”。[R7][R14]
- **推断**：2.x 不再把 AGENTS.md 作为主要 hand-off；若 `sdd-ready` 需要它，应由 `sdd-ready` 生成/维护，不依赖 OpenSpec marker block。

**人类门禁与自动化/CI**

- `openspec-propose` “Stops there; implementation waits for openspec-apply-change.” Quickstart 第 3 步“Review and correct the plan”：读 `proposal.md` → `specs/` → `tasks.md`，在任何代码存在前修计划。[R5][R8]
- `apply` 在任务不清/出错时 “pauses and asks”；`update-change` 只在确认后逐个工件写入；`archive-change` 在未完成任务或需 sync 时警告并询问；`verify-change` report-only。[R8]
- 非交互/CI 是**命令级**：`validate --all --json --no-interactive`、`show --no-interactive`、`archive -y`、`status --all --json`、`instructions --json`；`init --tools none` 只建 `openspec/`；`--copilot-cloud` 写 GitHub 托管 Copilot agent 文件；telemetry 在 CI 自动禁用。[R6][R1]
- **没有**官方“一句话到 PR 全自动 pipeline”文档；官方反复强调 review before code、apply 用 fresh context、遇阻暂停。[R5][R8]

### 1.2 对 sdd-ready 的设计含义

1. **推断：以 2.x 为目标并做版本探测。** 启动读 `openspec --version` 与 `openspec/config.yaml`；检测到 1.x 的 `project.md` 或 `/opsx:*` 走迁移分支，不直接删除。[R4][R14][R15]
2. **推断：不要生成 `openspec/project.md`。** 2.x 上下文入口是 `config.yaml` 的 `context`；`project.md` 是 legacy，官方迁移提示要求迁到 config.yaml，review 后再删。[R7][R11]
3. **推断：知识库分“入口/事实/决策/未知”四层并控预算。** `context` 上限 50KB，官方警告冗长规则让输出变差；`AGENTS.md` 做索引，`context` 只放跨 artifact 高信号事实，细节放 `docs/knowledge/*.md` 按需读。[R10][R11][R53]
4. **推断：把人类门禁显式建模。** OpenSpec propose 停在 plan；若 `sdd-ready` 要“一句话 → PR、只审最终 PR”，必须定义替代控制：预注册 scope/非目标、机器可执行验收、独立 verifier、PR 证据清单、高风险提前升级。[R5][R8][R57][R58]
5. **推断：validate 只当结构门。** 它明确是 structural；merge preflight 也只是 INFO，clean report 不保证 archive 成功。build/lint/test/类型/契约测试才是硬门；语义一致性交独立 reviewer 或人工 PR。[R6]
6. **推断：默认不要 `--skip-specs`，也不要在 PR 合并前 archive。** 前者只适用于确无行为变化的重构/工具/文档；后者会把未审查行为写成“当前事实”。建议 PR 合并后由 CI/维护者 archive。[R6][R9]
7. **推断：优先 config，谨慎 fork schema。** 团队约定多用 `rules`/`operations`；只有确需改 artifact 集合/顺序/模板才 fork。Fork 是快照，长期维护成本高。[R10][R12]
8. **推断：skills 采用“单一副本 + 链接”。** 2.x 写 `.agents/skills/`，再给各工具目录链接；`sdd-ready` 不要生成同名命令文件，以免与 `openspec update` 冲突；自己放独立目录（如 `.agents/skills/sdd-ready/`），不覆盖 `openspec-*`。[R7]

## 2. 其他 SDD 参考

### 2.1 GitHub Spec Kit

**事实**[R17][R18][R19][R20][R21][R22][R23]：

- 仓库 `github.com/github/spec-kit`，文档 `github.github.io/spec-kit/`；当前 **v1.4.5**（2026-11-25）；**MIT**；运行时 **Python 3.11+ + uv**；安装 `uv tool install specify-cli`，初始化 `specify init <project> --integration <agent>`。
- 命令：`/speckit-constitution`（每项目一次）→ `/speckit-specify` → 可选 `/speckit-clarify` → `/speckit-plan` → 可选 `/speckit-checklist` → `/speckit-tasks` → 可选 `/speckit-analyze` → `/speckit-implement` → `/speckit-converge`；重复 implement/converge 直到 `Converged`。
- 工件：`specs/NNN-feature/spec.md`、`plan.md`、`research.md`、`data-model.md`、`quickstart.md`、`contracts/`、`tasks.md`；`.specify/memory/constitution.md`；`.specify/feature.json` 记录 active feature。
- 模板：`spec-template.md`（User Scenarios、Requirements、Success Criteria、Assumptions）；`plan-template.md`（Technical Context、Constitution Check、Project Structure、Complexity Tracking）；`tasks-template.md`（Setup、Foundational、按 user story 分阶段、Polish）。
- 人类门禁：官方 Quickstart：“Invoke each `/speckit-*` skill separately … review the result before moving to the next step.” `plan-template` 有 “Constitution Check” gate；`/speckit-implement` 读 checklist checkbox，未完成会询问；`/speckit-analyze` 只读报告。
- 严格性：命令“designed to run in order”，但只有 `/speckit.specify` 严格必须先于 `/speckit.plan`；clarify/checklist/analyze 是可加质量门。

**设计含义（推断）**：constitution 适合承载不可变原则（架构边界、测试要求、依赖策略），可借“不变量”概念但不必复制多文件/feature 重量；clarify 的“最多 5 个 targeted questions”与“只问高影响未知”一致，但问题应来自代码证据/冲突检测；Spec Kit 需 Python+uv，不适合作为 `sdd-ready` 运行时依赖，最多做可选第二后端/迁移目标。[R19][R23][R29]

### 2.2 AWS Kiro specs

**事实**[R24][R25][R29]：

- 固定三文件：`requirements.md`（或 bugfix 的 `bugfix.md`）、`design.md`、`tasks.md`；三种变体 Feature Specs（Requirements-First 或 Design-First）、Bugfix Specs、Quick Spec。
- Kiro 是 AWS 的托管 IDE/CLI/Web 产品；Thoughtworks 将其列为 vendor-specific IDE 方案（IDE lock-in 风险），Böckeler 的试验也是 VS Code-based distribution。[R26][R29]
- Requirements 用 **EARS** 简化记法：`WHEN [condition/event] THE SYSTEM SHALL [expected behavior]`；每条 requirement 可追踪、可测试。
- Design 含架构、sequence diagram、数据流、错误处理、测试策略；Tasks 可逐项执行/追踪。
- Quick Spec “runs all three phases automatically without approval gates between them”；标准 Feature Spec 有阶段审批门；有 Analyze Requirements（design 前查逻辑不一致、歧义、冲突、缺口）；有 steering/memory bank（如 `product.md`、`structure.md`、`tech.md`）作为项目上下文。
- **UNVERIFIED**：Kiro 是 AWS 托管产品；官方 docs 未给开源许可证或自托管 runtime 说明。

**设计含义（推断）**：EARS 是比 OpenSpec `Requirement + Scenario` 更紧凑的单句行为契约，可做歧义检查/写作提示，但不要混进 OpenSpec delta 格式；Design-First 值得借鉴：棕地常先有架构约束再反推 requirements，`sdd-ready` 应支持“从代码/架构证据反推候选需求”，标记待确认；Quick Spec 说明“跳过阶段门”是明确产品选项，但审查负担后移，必须用更强最终验证补偿。[R9][R25]

### 2.3 Thoughtworks Technology Radar

**事实**[R26][R27][R28]：

- **Spec-driven development**：2025-11-05，**Assess**；页面现标注 “NOT ON THE CURRENT EDITION”。要点：工作流“elaborate and opinionated”；任务大小/类型差异大；“some generate lengthy spec files that are hard to review”；PRD/user story 目标读者有时不清；“We may be relearning a bitter lesson — that handcrafting detailed rules for AI ultimately doesn't scale.”
- **OpenSpec**：2026-11-04，**Trial**（从 2026-04 Assess 升级）。适合棕地、把 specs retrofit 到既有代码；团队报告“more predictable agent output and fewer unintended changes”；差异化是 **spec-anchored**（delta against persistent source-of-truth spec）；警告：“spec files are Markdown that agents generate prolifically … maintaining the persistent spec still requires discipline.”
- **AI-driven documentation sprawl**：2026-11-04，**Caution**。AI/SDD 工具（Spec-kit、BMAD）生成大量 Markdown；“documentation rarely passes through automated quality gates or CI tests”；仓库积累 verbose、unmaintained、contradictory specs，形成 “big ball of documentation mud”；过期文档消耗 context、误导 agent；团队必须“treat Markdown as a first-class artifact, spending deliberate human effort to prune, refine and consolidate generated context files”。

**设计含义（推断）**：这三条几乎定义 `sdd-ready` 的成败标准——不是生成更多文档，而是可审查、可维护、可裁剪；知识库需 owner、last_verified、source hash、删除/合并策略，否则就是 doc sprawl。OpenSpec 的 spec-anchored 更适合棕地，但主 specs 必须持续维护；Radar 的“长篇 spec 难 review”要求对 proposal/spec/design/tasks 设长度预算和“非目标”章节。[R26][R27][R28]

### 2.4 权威批评与失败模式

**事实（Böckeler / martinfowler.com，2025-10-15）**[R29]：

- 三种层级：**spec-first**（为当前任务写 spec）、**spec-anchored**（任务完成后保留并持续演化）、**spec-as-source**（spec 是主源，人只改 spec）。多数工具是 spec-first，是否 spec-anchored/如何维护常含糊。
- Kiro 在她的试验中更像 spec-first；Spec Kit 虽称“living specs”，但每个 spec 建分支，更像“change 生命周期内的 living artifact”，不是 feature 生命周期。
- Spec Kit 的 checklist 是“definition of done”，但“interpreted by AI, so there is no 100% guarantee that they will be respected”。
- 评估 SDD 工具很耗时：要覆盖不同规模、greenfield/brownfield，并认真 review/revise 中间工件；粗略浏览不够。

**设计含义（推断）**：`sdd-ready` 应明确支持 **spec-anchored**：主 specs 长期存在，change 是 delta，否则 archive 后 specs 会腐烂；“AI 解释 checklist”不是强制门，只有测试/lint/类型/契约/脚本等可执行检查才是硬门；评估要记录 review 时间、返工、spec 漂移，而不是只看“agent 说完成了”。[R27][R29]

## 3. AGENTS.md

**事实**[R30][R31]：

- “a simple, open format for guiding coding agents”；官方称 **60k+ open-source projects** 使用；由 **Agentic AI Foundation（Linux Foundation）** 托管。
- **没有必需字段**；标准 Markdown，标题随意。推荐内容：Project overview、Build/test commands、Code style、Testing instructions、Security considerations、PR instructions、commit message 规范、部署步骤等。
- 嵌套：monorepo 子项目放第二个 `AGENTS.md`；“Agents automatically read the nearest file in the directory tree, so the closest one takes precedence”；官方举例 OpenAI 主仓有 88 个 AGENTS.md。冲突：**最近文件胜出；用户 chat prompt 覆盖一切**。
- 支持工具包括 OpenAI Codex、Jules、Factory、Aider、goose、opencode、Zed、Warp、VS Code、Devin、UiPath、Junie、Amp、Cursor、RooCode、Gemini CLI、Kilo Code、Phoenix、Semgrep、GitHub Copilot、Ona、Windsurf、Augment 等。
- Codex 加载：启动构建 instruction chain；全局 `~/.codex/AGENTS.override.md` 优先，否则 `~/.codex/AGENTS.md`；项目从 root 走到 cwd，每层 `AGENTS.override.md` → `AGENTS.md` → fallback；root→cwd 拼接，越近越靠后、覆盖前面。
- Codex 大小：跳过空文件；**合并大小达到 `project_doc_max_bytes`（默认 32 KiB）停止追加**；可提高上限或拆分到嵌套目录。验证：`codex --ask-for-approval never "Summarize the current instructions."`。
- **大小期望**：AGENTS.md 官网没有统一字数/行数建议；唯一可验证硬预算是 Codex 默认 **32 KiB 合并上限**，这是工具实现细节，不是规范要求。[R31]

**设计含义（推断）**：

1. **AGENTS.md 是 dispatcher，不是知识库。** 根文件放“项目是什么、先读哪些文件、常用命令、禁止事项、完成定义、何时停下来问人”；领域细节放 `docs/knowledge/`，用链接/读取顺序指过去，避免 32 KiB 截断。[R30][R31]
2. **monorepo 用嵌套 AGENTS.md。** 扫描 workspace 边界（`package.json` workspaces、`pnpm-workspace.yaml`、`go.work`、`Cargo.toml` workspace、`pom.xml` modules 等），在子项目放精简覆盖，而不是巨型根文件。[R30]
3. **不写代码级细节。** 命令、路径、边界、验证方式可写；类/函数/实现步骤不要写，否则过时且与“docs 不是自然语言代码”冲突。[R30][R39]
4. **为不读 AGENTS.md 的工具做适配。** 例如 Claude Code 主要读 `CLAUDE.md`；生成根 AGENTS.md 后按需生成/链接 `CLAUDE.md` 或工具专属 instructions，不假设一个文件通吃。[R30]

## 4. Agent Skills 格式

**事实：Agent Skills 开放规范**[R32][R33][R34][R35]

目录：`skill-name/SKILL.md`（必需）+ `scripts/`（可执行）+ `references/`（按需文档）+ `assets/`（模板/图片/数据）。`SKILL.md` 必须 YAML frontmatter + Markdown。

| 字段 | 必需 | 约束 |
|---|---|---|
| `name` | 是 | 1–64 字符；小写字母/数字/连字符；不能以连字符开头/结尾；不能有连续 `--`；**必须与父目录名一致** |
| `description` | 是 | 1–1024 字符；非空；说明“做什么 + 什么时候用”；含匹配关键词 |
| `license` | 否 | 许可证名称或指向 bundled license 文件 |
| `compatibility` | 否 | 1–500 字符；环境要求（产品、系统包、网络等） |
| `metadata` | 否 | 字符串 key → 字符串 value 的 map |
| `allowed-tools` | 否 | 空格分隔的预批准工具字符串；**Experimental** |

- 渐进披露：启动只加载所有 skills 的 `name` + `description`（约 **100 tokens**/skill）；触发后加载完整 `SKILL.md`，建议正文 **< 5000 tokens**、**< 500 行**；`scripts/`/`references/`/`assets/` 只在需要时读取；脚本执行时只有输出进入 context。
- 文件引用用相对路径，且**只深一层**：`references/REFERENCE.md`、`scripts/extract.py`；避免多层嵌套。可用 `skills-ref validate ./my-skill` 校验。
- Anthropic 最佳实践：`name` ≤64、lowercase/numbers/hyphens、不能含 XML tags、不能含保留词 `anthropic`/`claude`；`description` 非空、≤1024、不能含 XML tags、写“what + when”、用第三人称；长内容拆引用文件；只加模型不知道的上下文。

**事实：OpenCode**[R36]：

- 项目 `.opencode/skills/<skill-id>/SKILL.md`；兼容 `.claude/skills`、`.agents/skills`；全局 `~/.config/opencode/skills`、`~/.claude/skills`、`~/.agents/skills`。
- 也支持扁平 `skills/review.md`；只有根级 `*.md` 或嵌套 `SKILL.md` 会被识别；一个含 `SKILL.md` 的目录就是一个 skill。
- **所有 frontmatter 运行时可选**；没有 `description` 不会被广告给模型。`metadata.opencode/autoinvoke: false` 或 `disable-model-invocation: true` 可隐藏；两者同时存在时 `opencode/autoinvoke` 优先。
- **skill ID 由路径决定**，不是 frontmatter `name`；`name` 只是显示名；路径 ID 大小写敏感。模型只看到 ID/name/description；加载时通过 `skill` tool 传 exact ID，正文（不含 frontmatter）进入对话，并提供 base directory + 最多 10 个 supporting file 路径。
- 优先级：内置 → `.claude/skills` → `.agents/skills` → `~/.config/opencode/skills` → `.opencode/skills` → 显式 `skills` 配置；后注册覆盖前面的。OpenCode 目前**不强制**规范的 name 模式、1–64 长度、name 与目录一致、description 最大长度。

**调用方式**：Claude 按 `description` 自动触发，或直接 `/skill-name`；OpenCode 通过 `skill` tool 传 path-derived ID；OpenSpec 在 Claude Code 用 `/openspec-propose`，Codex 用 `$openspec-propose`。[R34][R36][R1]

**设计含义（推断）**：

1. **`sdd-ready/SKILL.md` 必须短。** 目标 ≤500 行、≤5k tokens；模板/检查清单/示例/schema 片段放 `references/`，确定性操作放 `scripts/`（stdlib-only）。[R32][R53]
2. **frontmatter 用可移植字段。** `name` 用 kebab-case 且与目录一致；`description` 写清“what + when”，含 `SDD`、`OpenSpec`、`AGENTS.md`、`spec-driven` 等触发词；`license`/`compatibility`/`metadata` 可选；`metadata.opencode/autoinvoke` 只做可选适配。[R32][R36]
3. **渐进披露要真分层。** `SKILL.md` 只放“决策树 + 步骤 + 停止条件”；`references/` 放 OpenSpec 模板、AGENTS.md 模板、知识库 schema、审查清单；`scripts/` 放 `scan_repo.py`、`hash_manifest.py`、`validate_docs.py` 等。[R32][R35]
4. **跨工具测试。** 至少验证 Claude Code（`.claude/skills/`）、Codex（`$skill` / `.agents/skills/`）、OpenCode（`.opencode/skills/` 或 `.agents/skills/`）的发现与调用；OpenCode ID 来自路径，改名目录会改 ID。[R36]

## 5. 文档架构模式

**事实**：

- **C4**：`software system → container → component → code`，对应 system context/container/component/code 图。Code diagram 官方明确：“This is very much an optional level of detail … not recommended for anything but the most important or complex components.” “Recommended? **No**, particularly for long-lived documentation because most IDEs can generate this level of detail on demand.” 不同层变更速率不同：context 最慢、container 较慢、component 在活跃开发中可能频繁变化、code diagram 很快过时。[R37][R38][R39][R40]
- **arc42**：12 节——1 Introduction & Goals；2 Constraints；3 Context & Scope；4 Solution Strategy；5 Building Block View；6 Runtime View；7 Deployment View；8 Crosscutting Concepts；9 Architectural Decisions；10 Quality Requirements；11 Risks & Technical Debt；12 Glossary。Building Block View 是“mandatory for every architecture documentation”；写作原则：“Please prefer relevance over completeness. Specify important, surprising, risky, complex or volatile building blocks. Leave out normal, simple, boring or standardized parts of your system.” 许可证 CC BY-SA 4.0；C4 网站示例图/文本 CC BY 4.0。[R41][R42]
- **ADR**：adr.github.io 定义 ADR 捕获单个架构决策及 rationale；一组构成 decision log；ASR 是“对架构和质量有可度量影响的需求”。Nygard 模板：title、status、context、decision、consequences；MADR 更重（considered options/pros/cons、decision makers、confirmation、status）。Fowler：ADR 通常一页，含 decision/context/significant ramifications；**accepted 后不重写**，变更用新 ADR supersede 并链接；常见位置 `doc/adr`；每记录一个文件、单调编号、文件名含决策名；状态 proposed/accepted/superseded。[R43][R44]
- **Diátaxis**：tutorials、how-to guides、reference、explanation 四类，按用户需求组织，而不是按代码结构。[R45]

**设计含义（推断）：建议的知识库结构**

```text
AGENTS.md                         # 入口：读什么、按什么顺序、命令、停止条件
docs/knowledge/
├── 00-context.md                 # 系统目的、actors、外部系统、边界（C4 L1）
├── 10-containers.md              # 容器/服务/数据存储、职责、接口（C4 L2）
├── 20-invariants.md              # 领域不变量、安全/合规/兼容性约束
├── 30-decisions/ADR-0001-....md
├── 40-glossary.md                # 术语、别名、易混淆词
├── 50-reading-map.md             # 代码/测试/配置索引，不粘贴代码
└── 90-unknowns.md                # 未决问题、置信度、影响、owner、验证方式
```

- **只写 C4 L1/L2**：context + containers；component 只在“重要、复杂、易变”时写；code 级默认不写。[R39][R40]
- **不要搬 arc42 全 12 节**：选 1/3/4/5/8/9/11/12 的子集；第 5 节只写“重要/意外/风险/复杂/易变”的 building block。[R42]
- **决策用 ADR**：每决策一页、编号、状态、superseded 链接；不修改已 accepted 的 ADR。[R44]
- **每篇文档带元数据**：`source_paths`、`source_hash`、`last_verified`、`confidence`、`owner`。这是增量刷新与防 doc sprawl 的工程推断；Thoughtworks 要求把 Markdown 当 first-class artifact。[R28]
- **`50-reading-map.md` 是索引，不是代码解释**：列“要理解 X，先读 `src/x/...`、测试 `tests/x/...`、配置 `config/x...`”，不复制函数逻辑。依据：OpenSpec spec 指令明确“Avoid internal class/function names, library choices, step-by-step implementation details”；C4 不推荐 code-level 长期文档。[R9][R39]

## 6. 低依赖代码索引 / repo map

**事实：Aider repo map**[R46][R47]

- Aider 发送“a concise map of your whole git repository”，含最重要的 classes/functions 及类型、调用签名；帮助模型理解关系、复用现有抽象。
- 不是简单文件列表：用**图排序**（文件为节点、依赖为边）选最重要部分，塞进 token budget；`--map-tokens` 默认 **1k tokens**，随聊天状态动态调整。
- 依赖重量级：`grep-ast`、`tree-sitter-language-pack`、`tree-sitter`、`networkx`、`numpy`、`scipy` 等；Aider 自身 Apache-2.0。对零/近零依赖 skill 来说，直接嵌入其 repo map 不现实。[R47]

**事实：可选索引工具**

| 工具 | 事实 | 依赖/许可 | 适用性（推断） |
|---|---|---|---|
| **Universal Ctags** | 生成 language objects 的 tag index；支持大量语言；有 Windows/macOS/Linux 构建说明 | C；**GPL-2.0**；通常单原生二进制 | 可选：已安装则 `ctags -R` 产符号索引；不打包/不要求 |
| **tree-sitter** | parser generator + incremental parsing library；runtime **pure C11**、dependency-free；每种语言需单独 grammar/parser | runtime MIT；grammar 各自许可；多语言需编译/预编译 | 不适合零依赖默认；可作可选高精度后端 |
| **ast-grep** | 结构化搜索/替换/lint；Rust；20+ 语言；npm/cargo/brew/pip 安装 | MIT；外部二进制 | 可选：找定义/调用/危险模式的结构化查询 |
| **ripgrep** | 递归 regex，默认尊重 `.gitignore`、跳过隐藏/二进制；Windows/macOS/Linux first-class | Rust；MIT/Unlicense；单二进制 | 最适合的可选依赖：有 `rg` 用 `rg`，无则 `git grep`/stdlib |
| **llms.txt** | 网站根/子路径 Markdown 索引：H1 + 摘要 + 文件链接列表；v2 于 2026-08-10 更新；OpenAI/Anthropic/Gemini 文档站使用 | 文本规范，无运行时 | **不是仓库上下文标准**；不要替代 AGENTS.md；可作文档站点索引参考 |

**设计含义（推断）：默认 stdlib，外部工具全部 optional**

1. **默认索引器**：`pathlib`/`os.walk` + `git ls-files`（若在 git repo）+ 正则；识别语言/框架（扩展名、`package.json`、`pyproject.toml`、`go.mod`、`Cargo.toml`、`pom.xml`、`build.gradle`）、入口/边界（`main`、`cmd/`、`apps/`、`services/`、`packages/`、路由/控制器/迁移）、测试/CI（`tests/`、`__tests__/`、`.github/workflows/`、`Makefile`、`justfile`、`taskfile`）、符号启发式（`def`/`class`/`func`/`function`/`type`/`interface`/`struct`/`export` + 导入图）。
2. **可选加速**：检测 `rg`、`git grep`、`ctags`、`ast-grep`；有则用，无则降级；**不要**要求 tree-sitter/ctags/ast-grep 才能运行。
3. **索引缓存**：`.sdd-ready/index.json` 存 `path → hash → symbols/imports → doc_refs`；增量刷新只重算变更文件及反向依赖。这个“hash + 反向依赖”是工程推断，未找到直接主源；Aider 图排序与 C4“不同层变更速率不同”只提供间接支持。[R46][R40]
4. **repo map 只做索引，不做摘要**：输出“哪些文件/符号/测试/配置与某 capability 相关”，让 agent 按需读源码；不要在知识库写“这个函数做了什么”的自然语言复述。[R39][R9]

## 7. 上下文与验证证据

### 7.1 上下文工程

**事实（Anthropic, 2025-09-29）**[R53]：

- Context 是有限资源，存在“**context rot**”：token 越多，准确召回/长程推理越易下降；是性能梯度，不是硬 cliff。
- 核心原则：“find the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome.”
- System prompt 要“right altitude”：不是硬编码 if-else，也不是空泛高层；用 XML/Markdown 分区，保持最小充分信息。
- 工具结果/文件应“just in time”读取，不要全部常驻；Claude Code 的做法是 `CLAUDE.md` 启动加载，其他文件用 glob/grep 按需找。
- 子代理可隔离探索 context，只返回 1k–2k tokens 浓缩摘要。

**设计含义（推断）**：知识库应是“索引 + 按需读取”，不是把所有架构文档塞进 AGENTS.md；`SKILL.md` 只放路由逻辑，`references/` 按任务加载，`context` 只放跨任务高信号事实，代码细节让 agent 用 grep/read 取。[R53][R32]

### 7.2 自评审/自我修正的局限

**事实**：

- Huang et al., **“Large Language Models Cannot Self-Correct Reasoning Yet”**（ICLR 2024）：没有外部反馈时，LLM 的“intrinsic self-correction”在推理任务上效果有限，**有时性能还会下降**；需要外部反馈/验证器。[R55]
- Panickssery et al., **“LLM Evaluators Recognize and Favor Their Own Generations”**（2024）：LLM evaluator 存在 **self-preference**——给自生成文本更高分，而人类评审认为质量相当；self-recognition 能力与 self-preference 强度线性相关。[R56]
- Anthropic, **“Harness design for long-running application development”**（2026-03-24）：让 agent 评估自己产出时，“agents tend to respond by confidently praising the work—even when, to a human observer, the quality is obviously mediocre”；即使有可验证结果也会判断偏差。把**执行者与评判者分离**是强杠杆；独立 evaluator 仍需调教，但比让 generator 自我批评更可行。[R54]

**设计含义（推断）**：不要让同一 agent 既写 spec 又批准 spec；verify 应独立角色/独立 context/独立评分标准，最好由确定性检查 + 另一个模型/人类 reviewer 组成；“自评通过”是弱信号，只有测试/构建/lint/类型/契约/可复现 acceptance scenario 才是强信号；把“什么叫 ready”写成可检查 rubric，而不是自由心证。[R6][R55][R54]

### 7.3 人类监督

**事实**：

- OpenAI **Safety best practices**：“Wherever possible, we recommend having a human review outputs before they are used in practice. This is especially critical in high-stakes domains, and **for code generation**.” 人类应知道系统局限，并能访问验证所需原始信息。[R57]
- OpenAI **A Practical Guide to Building Agents**：人类干预两个触发——**超过失败阈值**、**高风险/不可逆/高代价动作**；“For a coding agent, this means handing control back to the user.” 高风险动作应在建立信任前触发人类监督。[R58]
- METR 2025 RCT：16 名经验丰富开源开发者，在自己熟悉的仓库上，允许用 AI 时任务时间 **+19%**（更慢），但开发者自认为 **快 20%**；说明自报生产力不可靠。2026-02 更新：新实验因选择偏差等“只能算很弱的证据”，但早期“感知与实测背离”仍是重要提醒。[R59][R60]

**设计含义（推断）**：“只在最终 PR 审查”可作默认，但不应是唯一门禁；高风险变更（认证/授权、数据迁移/删除、支付、公开 API、加密、权限、基础设施、依赖升级）应提前触发人类确认，这与 OpenAI high-risk trigger 一致；最终 PR 必须附 spec delta、验收场景、测试命令/结果、风险/回滚、与非目标对齐，不能只给“agent 说完成了”；不要用“开发者觉得更快”当成功指标，记录 lead time、review 时间、返工、逃逸缺陷、spec 漂移。[R57][R58][R59]

## 8. 结论：哪些设计假设有依据、哪些仍需验证

| # | 设计假设 | 证据 | 结论 |
|---|---|---|---|
| 1 | 以 OpenSpec 2.x（skills + `config.yaml`）为基线，而非 1.x `/opsx:*` + `project.md` | v2.2.0 release；2.x Setup/CLI/Skills；1.x README_OLD 旧布局 | **supported**（需版本探测与 1.x 迁移分支） |
| 2 | `openspec/project.md` 是项目上下文必选文件 | 2.x 标为 legacy，`init` 不复制；迁移提示要求迁到 `config.yaml` | **partially / outdated**：仅 1.x 成立 |
| 3 | OpenSpec 会生成/消费 `AGENTS.md` | 1.x 明确“always writes a managed AGENTS.md”；2.x skills-only，`init` 清理旧 marker，未描述生成 | **partially**：1.x 是；2.x 推断为否，`sdd-ready` 应自维护 |
| 4 | OpenSpec 支持自定义 schema/templates | `schema fork/init/validate/which`；`openspec/schemas/` + `schema.yaml` + `templates/`；标注 experimental | **supported**（实验性，fork 是快照） |
| 5 | OpenSpec 工作流包含人类门禁 | propose 停在 plan；review 后 apply；update-change 逐工件确认；archive 询问；verify report-only | **supported** |
| 6 | OpenSpec 支持非交互/CI | `validate --all --json --no-interactive`、`show --no-interactive`、`archive -y`、`status --json`、`instructions --json`；telemetry CI 关闭 | **partially**：命令级支持，无端到端自主 pipeline |
| 7 | 可在不改 OpenSpec 的前提下实现“一句话 → PR” | 无官方 autonomous 文档；OpenSpec 明确 review before code、遇阻暂停 | **unverified / partially**：需自己的编排、验证与停止条件 |
| 8 | 紧凑、证据支撑的知识库能提升 SDD 效果 | Anthropic 上下文工程；Thoughtworks 文档蔓延 Caution；C4/arc42 “少而关键” | **partially**：方向有强依据，无该 skill 直接 A/B |
| 9 | 文档不应记录代码级细节 | C4 code diagram “not recommended”；OpenSpec spec 指令禁内部类/函数名、库选择、逐步实现；arc42 “relevance over completeness” | **supported** |
| 10 | `AGENTS.md` 应作为根入口索引 | AGENTS.md 官方“README for agents”；Codex 最近文件优先、32 KiB 上限；60k+ 项目使用 | **supported**（并非所有工具都读它） |
| 11 | Agent Skills 格式可跨工具移植 | 开放规范；Claude/OpenCode 支持；OpenCode 有兼容路径但 ID/字段语义有差异 | **supported / partially**：核心字段可移植，客户端行为不完全一致 |
| 12 | 零/近零依赖代码索引可行 | stdlib + git 可做文件/语言/导入/符号启发式；rg/ctags/ast-grep/tree-sitter 都可选 | **partially**：可行，精度低于 tree-sitter/ctags，需明确降级 |
| 13 | 用 hash/git diff 做增量刷新足够 | 无直接主源；C4 层级变更速率、Aider 图排序只间接支持 | **unverified**：工程推断，需真实仓库验证 |
| 14 | 只在最终 PR 审查就足够安全 | OpenAI 明确建议 human review，尤其 code generation；高风险动作应提前监督 | **partially / risky**：默认可行，高风险变更需提前升级 |
| 15 | `openspec validate` 能证明 spec 语义正确 | 官方定义为 structural；merge preflight 是 INFO；clean report 不保证 archive 成功 | **unverified / false**：只证明结构，不证明语义 |
| 16 | SDD 会降低 review 负担 | Thoughtworks：长篇 spec 难 review、目标读者不清；Böckeler：checklist 由 AI 解释，无 100% 保证 | **partially / counter-evidence**：负担可能转移而非消失 |
| 17 | OpenSpec archive 能防止 spec drift | archive 合并 delta；但 `--skip-specs`、PR 前 archive、长期不维护都会 drift | **partially**：机制存在，依赖纪律 |
| 18 | 多仓库需要 OpenSpec Stores | Stores 仍 beta；单仓库不需要 | **partially**：v1 可不做，保留扩展点 |

**仍需验证（UNVERIFIED）**：真实棕地仓库上知识库是否减少返工（需 A/B）；“一句话 → PR、只审最终 PR”的缺陷逃逸率（无公开 RCT）；增量刷新 hash/依赖图在 monorepo/生成代码/动态语言上的召回率；OpenSpec 2.x 未来是否重引入 AGENTS.md 或改 skills 布局；Kiro 许可证/自托管能力。

## 参考来源

> 以下均为 2026-11-28 访问；标题保留英文原文，编号对应正文 `[Rn]`。

1. **Fission-AI/OpenSpec** — GitHub. https://github.com/Fission-AI/OpenSpec
2. **OpenSpec v2.2.0 — The /openspec skill router** — GitHub Releases. https://github.com/Fission-AI/OpenSpec/releases/tag/v2.2.0
3. **@fission-ai/openspec 2.2.0** — npm registry. https://registry.npmjs.org/@fission-ai/openspec/latest
4. **Installation** — OpenSpec Docs. https://openspec.dev/docs/installation
5. **Quickstart** — OpenSpec Docs. https://openspec.dev/docs/quickstart
6. **CLI Reference** — OpenSpec Docs. https://openspec.dev/docs/cli
7. **Set up your project** — OpenSpec Docs. https://openspec.dev/docs/setup
8. **Skills** — OpenSpec Docs. https://openspec.dev/docs/skills
9. **spec-driven** — OpenSpec Docs. https://openspec.dev/docs/schemas/spec-driven
10. **Project configuration** — OpenSpec Docs. https://openspec.dev/docs/project-config
11. **Project configuration (config.yaml)** — OpenSpec Docs. https://openspec.dev/docs/configuration/config-yaml
12. **Schemas** — OpenSpec Docs. https://openspec.dev/docs/customize-schemas
13. **Profiles** — OpenSpec Docs. https://openspec.dev/docs/profiles
14. **README_OLD.md (OpenSpec 1.x)** — GitHub. https://github.com/Fission-AI/OpenSpec/blob/main/README_OLD.md
15. **Upgrade to 2.0** — OpenSpec Docs. https://openspec.dev/docs/upgrade-to-2
16. **Supported tools** — OpenSpec Docs. https://openspec.dev/docs/supported-tools
17. **github/spec-kit** — GitHub. https://github.com/github/spec-kit
18. **Spec Kit 1.4.5** — GitHub Releases. https://github.com/github/spec-kit/releases/tag/v1.4.5
19. **Agentic SDD** — Spec Kit Documentation. https://github.github.io/spec-kit/reference/agentic-sdd.html
20. **Spec-Driven Development Quickstart** — Spec Kit Documentation. https://github.github.io/spec-kit/quickstart.html
21. **spec-template.md** — github/spec-kit. https://github.com/github/spec-kit/blob/main/templates/spec-template.md
22. **plan-template.md** — github/spec-kit. https://github.com/github/spec-kit/blob/main/templates/plan-template.md
23. **constitution.md** — github/spec-kit. https://github.com/github/spec-kit/blob/main/.specify/memory/constitution.md
24. **Specs** — Kiro Docs. https://kiro.dev/docs/specs/
25. **Feature Specs** — Kiro Docs. https://kiro.dev/docs/specs/feature-specs/
26. **Spec-driven development** — Thoughtworks Technology Radar, Nov 2025. https://www.thoughtworks.com/radar/techniques/spec-driven-development
27. **OpenSpec** — Thoughtworks Technology Radar, Nov 2026. https://www.thoughtworks.com/radar/tools/openspec
28. **AI-driven documentation sprawl** — Thoughtworks Technology Radar, Nov 2026. https://www.thoughtworks.com/radar/techniques/ai-driven-documentation-sprawl
29. **Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl** — Birgitta Böckeler, martinfowler.com, 2025-10-15. https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
30. **AGENTS.md** — agents.md, Agentic AI Foundation / Linux Foundation. https://agents.md/
31. **Custom instructions with AGENTS.md** — OpenAI Codex Docs. https://developers.openai.com/codex/guides/agents-md
32. **Specification** — Agent Skills. https://agentskills.io/specification
33. **Agent Skills Overview** — Agent Skills. https://agentskills.io/home
34. **Agent Skills** — Claude Platform Docs. https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview
35. **Skill authoring best practices** — Claude Platform Docs. https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices
36. **Skills** — OpenCode Docs. https://opencode.ai/docs/skills/
37. **The C4 model for visualising software architecture** — C4 model. https://c4model.com/
38. **Abstractions** — C4 model. https://c4model.com/abstractions
39. **Code diagram** — C4 model. https://c4model.com/diagrams/code
40. **Diagrams FAQ** — C4 model. https://c4model.com/diagrams/faq
41. **arc42 Template Overview** — arc42. https://arc42.org/overview
42. **5. Building Block View** — arc42 Documentation. https://docs.arc42.org/section-5/
43. **ADR Templates** — adr.github.io. https://adr.github.io/adr-templates/
44. **Architecture Decision Record** — Martin Fowler, 2026-03-24. https://martinfowler.com/bliki/ArchitectureDecisionRecord.html
45. **Diátaxis** — Daniele Procida. https://diataxis.fr/
46. **Repository map** — Aider Docs. https://aider.chat/docs/repomap.html
47. **requirements.txt** — Aider-AI/aider. https://github.com/Aider-AI/aider/blob/main/requirements.txt
48. **Universal Ctags Hacking Guide** — Universal Ctags Docs. https://docs.ctags.io/en/latest/
49. **Tree-sitter Introduction** — Tree-sitter Docs. https://tree-sitter.github.io/tree-sitter/
50. **ast-grep** — ast-grep Docs. https://ast-grep.github.io/
51. **BurntSushi/ripgrep** — GitHub. https://github.com/BurntSushi/ripgrep
52. **The /llms.txt file, v2** — Jeremy Howard, llmstxt.org. https://llmstxt.org/
53. **Effective context engineering for AI agents** — Anthropic Engineering, 2025-09-29. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
54. **Harness design for long-running application development** — Anthropic Engineering, 2026-03-24. https://www.anthropic.com/engineering/harness-design-long-running-apps
55. **Large Language Models Cannot Self-Correct Reasoning Yet** — Jie Huang et al., ICLR 2024, arXiv:2310.01798. https://arxiv.org/abs/2310.01798
56. **LLM Evaluators Recognize and Favor Their Own Generations** — Panickssery, Bowman, Feng, 2024, arXiv:2404.13076. https://arxiv.org/abs/2404.13076
57. **Safety best practices** — OpenAI API Docs. https://developers.openai.com/api/docs/guides/safety-best-practices
58. **A Practical Guide to Building AI Agents** — OpenAI, 2026-01-15. https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/
59. **Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity** — METR, 2025-07-10. https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
60. **We are Changing our Developer Productivity Experiment Design** — METR, 2026-02-24. https://metr.org/blog/2026-02-24-uplift-update
61. **docs/cli.md** — Fission-AI/OpenSpec. https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md
62. **docs/concepts.md** — Fission-AI/OpenSpec. https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md
