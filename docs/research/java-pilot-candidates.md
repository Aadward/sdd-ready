# Java 试点候选（sdd-ready）

> **最终选择**：项目设计最终选 `eclipse-ee4j/cargotracker` 作为第一站（legacy-ish），`1chz/realworld-java21-springboot3` 作为现代对照。本文的“推荐试点顺序”是候选研究阶段的建议，最终以 `docs/design-final.md` 为准。
>
> **研究日期**：2026-11-28。所有 URL 均在此日访问。
> **方法**：GitHub API 读取 stars / license / default_branch / pushed_at；`git clone --depth 1` 后统计 `*.java` 行数与文件数；在本机 **JDK 21.0.6、无全局 Maven/Gradle** 下用各仓库 wrapper 做构建/测试抽检。LOC 含空行和注释，仅用于量级比较。
> **标记**：**事实**＝已核对仓库文件、GitHub API 或本地命令；**推断**＝基于代码/配置的合理判断；**UNVERIFIED**＝未实测或只有 README 声明。

## 结论

5 个候选都满足 Apache-2.0 / MIT / BSD / EPL 类宽松许可，规模 1.6k–7.7k main LOC，均有真实业务规则和测试。推荐顺序：

1. **1chz/realworld-java21-springboot3**（现代 Spring Boot，最低风险）
2. **eclipse-ee4j/cargotracker**（legacy-ish Jakarta EE + 丰富物流域）
3. **mohamed20o03/hotel-booking-system**（更丰富预订/库存/支付域，可构建；社区验证弱）

**Library** 是领域语料最好、最适合测试“证据冲突/隐式规则”的候选，但当前构建失败，需先做 POM 现代化；**PetClinic** 作为干净基线/对照组。

## 对比表

| # | 仓库 | 许可 | Stars | 默认分支最后提交 | Java / 构建 | 栈 / DB | 规模（main/test LOC；文件） | 领域 | 测试 / 文档 | JDK 21 + 无全局构建 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [1chz/realworld-java21-springboot3](https://github.com/1chz/realworld-java21-springboot3) | MIT | 199 | 2025-09-18 | 21 / Gradle 8.5 wrapper | Spring Boot 3.3、MVC、Data JPA、Security OAuth2 Resource Server、H2、Caffeine | 2.4k / 1.4k；72 / 16 文件；3 模块 | 文章、评论、收藏、关注、Feed | 16 个测试源文件；OpenAPI 3.0.1（12 个 path）+ Postman + ReDoc | ✅ wrapper；本机用 Gradle 8.10 验证测试通过（需补 `junit-platform-launcher`） |
| 2 | [eclipse-ee4j/cargotracker](https://github.com/eclipse-ee4j/cargotracker) | MIT（已核对 LICENSE.md） | 396 | 2026-08-02 | 11 / Maven 3.9.16 wrapper | Jakarta EE 10、JSF/PrimeFaces、CDI/EJB、JPA/EclipseLink、JMS、Payara 6；H2 默认、云上 PostgreSQL | 6.0k / 1.4k；103 / 9 文件；1 个 WAR | 货运订舱、路由、交付跟踪 | 9 个测试源文件（含 Arquillian）；README + 外部项目站；无 OpenAPI | ✅ `mvnw -DskipTests package` 成功；⚠ 全量测试需 Payara/Arquillian |
| 3 | [mohamed20o03/hotel-booking-system](https://github.com/mohamed20o03/hotel-booking-system) | MIT | 1 | 2026-07-26 | 21 / Maven 3.9.16 wrapper | Spring Boot 4.1、MVC、Data JPA、Security/JWT、PostgreSQL、Redis | 7.7k / 4.6k；92 / 29 文件；1 模块 | 酒店预订、按夜库存、按日定价、支付、维护封房 | 29 个测试源文件；README + ARCHITECTURE/API/SECURITY 三份文档；无 OpenAPI（API.md 为准） | ✅ `mvnw -DskipTests package` 成功；⚠ 测试需 Docker/Testcontainers |
| 4 | [ddd-by-examples/library](https://github.com/ddd-by-examples/library) | MIT | 6,076 | 2026-09-17 | 11 / Maven 3.5.3 wrapper | Spring Boot 2.2.0.M6、Spring Data JDBC、HATEOAS、Vavr、Spock、ArchUnit；H2 | 3.0k / 2.0k；89 / 37 文件；1 模块（模块化包） | 图书馆借阅：馆藏、馆员/读者、借出、预约 | 37 个测试源文件（29 个 Groovy/Spock）；README 696 行 + docs/ 61 个文件；无 OpenAPI | ❌ 构建失败：Spring Boot 2.2.0.M6 插件无法解析；需先修 POM |
| 5 | [spring-projects/spring-petclinic](https://github.com/spring-projects/spring-petclinic) | Apache-2.0 | 9,684 | 2026-11-26 | 17 / Maven 3.9.16 + Gradle 9.5.1 wrapper | Spring Boot 4.2、MVC/Thymeleaf、Data JPA、H2；MySQL Testcontainers、Postgres Docker Compose | 1.6k / 2.0k；30 / 20 文件；1 模块 | 宠物诊所：主人、宠物、就诊、兽医 | 20 个测试源文件；`mvnw test` 81 个测试、4 skipped；README；无 OpenAPI | ✅ `mvnw test` BUILD SUCCESS |

> Stars 与 license 来自 GitHub API；表中“最后提交”是默认分支 `git log -1` 的日期。Cargo 的 API `pushed_at` 为 2026-10-07，但默认分支最后提交为 2026-08-02（其他分支有更新）。

## 候选详述

### 1. 1chz/realworld-java21-springboot3（现代首选）

**事实卡**

- Java 21；Spring Boot 3.3.0；Gradle 8.5 wrapper（Kotlin DSL）；3 个模块：`module/core`、`module/persistence`、`server/api`（项目名 `realworld`）。
- 72 个 main Java 文件按模块拆分（core 22、persistence 17、api 33）；2,383 main LOC、1,357 test LOC。
- H2 内存库（MySQL 模式），`schema.sql` 初始化；无 Testcontainers，不需要外部 DB。
- README 明确模块结构、数据库结构、运行/测试/E2E；`api-docs/openapi.yaml` 为 OpenAPI 3.0.1，覆盖 12 个 path；另有 Postman collection 和 ReDoc 站点。
- 测试：16 个测试源文件，JUnit 5；`./gradlew test`。本机验证见“运行记录”。

**可测试的业务规则**

1. 文章标题唯一；`slug` 由标题小写、空白转 `-` 生成，标题更新会重新生成 slug（`Article.java`、`ArticleService.write/editTitle`）。DB 对 `slug`、`title` 都有 unique 约束。
2. 只有作者能编辑/删除文章；只有评论作者能删除评论（`ArticleService`、`ArticleCommentService`）。
3. 收藏是“用户 × 文章”唯一关系；重复收藏/取消收藏会抛错；文章详情返回 `favoritesCount`（`ArticleService.favorite/unfavorite`）。
4. Feed 只包含当前用户关注作者的文章（`ArticleService.getFeeds`）。
5. 分页参数校验：`page >= 0`、`1 <= pageSize <= 50`（`ArticleFacets`）。
6. 用户名/邮箱唯一；JWT 认证；关注/取关接口幂等（`UserService`、`UserRelationshipService`）。

**为什么适合 / 风险**

- 适合：现代 Java 21 + Spring Boot 3，构建和测试成本低；OpenAPI 提供产品上下文，但作者权限、slug 冲突、收藏幂等、Feed 范围等规则仍要读代码才能确认，正好测试“文档→代码锚点”的推断。
- 风险：RealWorld 是受约束的参考应用，产品范围窄（2.4k LOC）；199 stars、单一维护者；README 自述“输入校验未实现”，可作为第一个 SDD 变更，但也说明边界条件不完整；Gradle wrapper 在本机下载曾卡住，且 Gradle 8.10 需要显式 `junit-platform-launcher`（仓库固定 8.5，未完成该版本实测）。

**本机运行**

- `gradlew`/`gradlew.bat` 存在；JDK 21 兼容。
- 本机 `gradlew test` 的 8.5 分发包下载停滞；改用本机已有 Gradle 8.10 + 临时 init script 补 `junit-platform-launcher` 后 `BUILD SUCCESSFUL`。这是环境/工具链问题，不是测试失败。

### 2. eclipse-ee4j/cargotracker（legacy-ish，物流域）

**事实卡**

- Java 11（`maven.compiler.release=11`）；Maven WAR；Maven wrapper 3.9.16；单个 WAR，包结构为 `domain` / `application` / `infrastructure` / `interfaces`。
- Jakarta EE 10：JSF/PrimeFaces、CDI、EJB、JPA/EclipseLink、JMS、Batch、REST；Payara 6.2025.5（也支持 GlassFish/Open Liberty profile）。
- 默认 JTA 数据源 `java:app/jdbc/CargoTrackerDatabase`；本地 Payara 默认 H2，云 demo 用 PostgreSQL；测试使用 Arquillian + Payara Micro managed container，无 Testcontainers。
- 103 个 main Java 文件 / 5,977 LOC；9 个 test 源文件 / 1,373 LOC。
- 文档：README 131 行，详细运行/探索说明；更多在外部项目站 <https://eclipse-ee4j.github.io/cargotracker/>；无 OpenAPI，REST 资源需从代码发现。
- 构建：本机 `mvnw -DskipTests package` **BUILD SUCCESS**（JDK 21）。

**可测试的业务规则**

1. `RouteSpecification`：起点 ≠ 终点；行程必须从起点出发、在终点结束，且最终到达时间必须**严格早于** arrival deadline（`isSatisfiedBy` 用 `isAfter`）。
2. `HandlingEvent`：`LOAD`/`UNLOAD` 必须有 voyage；`RECEIVE`/`CLAIM`/`CUSTOMS` 禁止带 voyage（构造器和 `Type.requiresVoyage/prohibitsVoyage`）。
3. `Delivery` 是从 handling history 派生的快照：只有最后事件为 `CLAIM` 且发生在最终目的地才可算 claimed；行程不满足 route spec 时为 misdirected；运输状态在 NOT_RECEIVED / IN_PORT / ONBOARD_CARRIER / CLAIMED 间推导。
4. Cargo 的 origin 由初始 `RouteSpecification` 派生，类注释声明“不随改航线变化”，JPA 列也标记 `updatable=false`；改目的地/改航线只替换 route spec 并同步重算 delivery；分配 itinerary 也会触发重算（`Cargo.specifyNewRoute/assignToRoute`）。
5. `Itinerary.isExpected`：RECEIVE 必须发生在第一段装货地；LOAD/UNLOAD 必须匹配某一段的装/卸地和 voyage；CLAIM 必须发生在最后一段卸货地；CUSTOMS 可在任意点。
6. 路由服务通过图遍历找可行航线；不是简单 CRUD（`GraphTraversalService` / `RoutingService`）。

**为什么适合 / 风险**

- 适合：典型“旧架构 + 真领域”组合，规则集中在聚合和值对象中，README 只给产品级说明，适合测试从代码反推不变量；MIT 许可、可构建、测试覆盖领域层。
- 风险：Java 11 / Jakarta EE / WAR / JSF，不是 Spring Boot；完整测试需要下载并启动 Payara，Windows 上 Arquillian 可能较慢/易受路径影响；README 说“some tests use Arquillian”，全量测试未在本机跑；85 MB 仓库；无 in-repo OpenAPI。

**本机运行**

- `./mvnw -DskipTests package` 成功（需设置 `JAVA_HOME`）。
- `./mvnw test` 未跑：会走 Arquillian/Payara managed container，属于重型集成测试；建议试点先用领域单测 + `package` 做门禁，再逐步接入容器测试。

### 3. mohamed20o03/hotel-booking-system（更丰富领域；新项目）

**事实卡**

- Java 21；Spring Boot 4.1.0；Maven wrapper 3.9.16；单模块、分层包（controller/service/repository/model/security）。
- 92 个 main Java 文件 / 7,701 LOC；29 个 test 源文件 / 4,576 LOC；README 声称 170 个测试（**UNVERIFIED**：本机 Docker daemon 未启动，未跑全量）。
- PostgreSQL + Redis；集成测试用 Testcontainers（`AbstractIntegrationTest` 启动 PostgreSQL 17 + Redis 7）；本地运行需 `docker compose up -d`。
- 文档质量高：`README.md`、`docs/ARCHITECTURE.md`、`docs/API.md`、`docs/SECURITY.md`；API.md 是权威 HTTP 契约，OpenAPI 因 Spring Boot 4 兼容性暂缓。
- 构建：`mvnw -DskipTests package` **BUILD SUCCESS**（JDK 21）。
- 事实：仓库 2026-06 创建，1 star、0 fork；单作者。

**可测试的业务规则**

1. 预订状态机：PENDING →（支付）CONFIRMED →（入住）CHECKED_IN →（退房）CHECKED_OUT；PENDING → EXPIRED；PENDING/CONFIRMED → CANCELLED；CONFIRMED → NO_SHOW。只有 PENDING/CONFIRMED 持有库存、可取消；其他状态转换在 service 层拒绝。
2. 库存是“房型 × 每晚”的计数，不是预订时锁定具体房间；任一晚缺行=未开售，任一晚余量为 0=售罄；可售量取所有夜的最小值（`InventoryService`）。
3. 防超卖：`RoomTypeInventoryRepository.lockForStay` 对每晚行加悲观写锁（`SELECT ... FOR UPDATE`），竞争最后一间的两个事务串行化。
4. 定价按半开区间 `[checkIn, checkOut)` 逐夜计算，退房日不计费；rate plan 的日期覆盖优先，否则用房型 base rate；rate plan 必须属于该房型；预订时冻结逐夜价格（`PricingService`、`ReservationService`）。
5. 新预订持有库存 30 分钟（`HOLD_DURATION`）；未支付由 `HoldExpirySweeper` 过期；支付与过期竞争同一 PENDING 预订时用 `@Version` 乐观锁，失败方干净回滚。
6. 附加服务（早餐/停车）绑定到预订，行价由服务端冻结；维护封房会从入住分配和可售库存中排除。

**为什么适合 / 风险**

- 适合：业务规则密集（状态机、库存、定价、支付竞态），有真实并发/一致性测试和架构文档，Java 21 + Maven wrapper，适合做“跨聚合/跨状态机”的自主变更；比 Library 更容易直接跑起来。
- 风险：**社区验证很弱**（1 star、2026-06 新建、单作者），不适合作为生产依赖；全量测试依赖 Docker/Testcontainers（本机 Docker daemon 未运行）；Spring Boot 4.1 较新；代码注释和 docs 已经把规则讲得很细，留给“隐式推断”的空间小于 Library；包名 `com.Abdelwahab` 与项目命名不一致，属于整理点。

**本机运行**

- `./mvnw -DskipTests package` 成功。
- 全量测试需先启动 Docker Desktop，再 `./mvnw test`；未实测，标记 **UNVERIFIED**。

### 4. ddd-by-examples/library（最佳领域语料；构建需修）

**事实卡**

- Java 11；Spring Boot 2.2.0.M6（milestone）；Spring Data JDBC、HATEOAS 1.0.0.BUILD-SNAPSHOT、Vavr、Lombok；Spock 1.2 / Groovy 2.5、ArchUnit 0.9.3；Maven wrapper 3.5.3；单 Maven 模块，按 bounded context 分包（catalogue、lending）。
- 89 个 main Java 文件 / 2,977 LOC；37 个 test 源文件（29 Groovy + 8 Java）/ 1,992 LOC。
- H2 内存库；无 Testcontainers；一个 `PatronProfileController` 暴露 profile/holds/checkouts REST 端点，无 OpenAPI。
- 文档：README 696 行，包含完整领域描述；`docs/` 61 个文件（Big Picture EventStorming、Example Mapping、Design Level、图片）；领域语料质量在 5 个候选中最高。
- 构建：`mvnw -DskipTests compile` **BUILD FAILURE**——`spring-boot-maven-plugin:2.2.0.M6` 当前无法从配置的 `repo.spring.io/plugins-release` 解析（401）；不是代码编译错误，而是 2019 milestone 依赖的仓库/凭据问题。

**可测试的业务规则**

1. 普通读者最多 5 个 hold；研究者不限（`PatronHolds.MAX_NUMBER_OF_HOLDS=5`、`PlacingOnHoldPolicy.regularPatronMaximumNumberOfHoldsPolicy`）。
2. 受限图书（restricted）只能由研究者借阅；open-ended hold 也只能由研究者申请（`onlyResearcherPatronsCanHoldRestrictedBooksPolicy`、`onlyResearcherPatronsCanPlaceOpenEndedHolds`）。
3. 在某分馆有 **≥2** 个逾期 checkouts 的读者，不能在该分馆下 hold（`overdueCheckoutsRejectionPolicy` + `OverdueCheckouts.MAX_COUNT_OF_OVERDUE_RESOURCES=2`）。**注意**：README 写的是 “more than two”（多于两个），代码是 `>= 2`（两个或以上），这是一个真实的文档/代码冲突，非常适合测试 `UNKNOWNS` 和证据优先级。
4. checkout 最长 60 天（`CheckoutDuration.MAX_CHECKOUT_DURATION=60`）。
5. 闭口 hold 到期会过期；open-ended hold 直到 checkout 才完成；每日 sheet 负责扫描 expiring holds / overdue checkouts（`HoldsToExpireSheet`、`CheckoutsToOverdueSheet`）。
6. 同一本书同一时间只能有一个 active hold；图书实例必须已有匹配 ISBN 的目录记录；书名、价格非空；实例分为 circulating/restricted（catalogue + lending 代码）。

**为什么适合 / 风险**

- 适合：领域规则最丰富、文档最强的“上下文推断”语料；README 与代码存在细微冲突，正好测试 sdd-ready 的证据分级、UNKNOWNS 和假设记录；Spock 测试覆盖大量规则。
- 风险：2019 年技术栈；Spring Boot 2.2.0.M6 + HATEOAS snapshot 已不可稳定解析，Maven wrapper 3.5.3 也偏旧；Groovy 2.5/Spock 1.2 与 JDK 21 的兼容性风险高（**推断**，未实测）；没有 OpenAPI，产品是模块化单体而非 Web API 优先；文档很厚，可能减少“从代码推断”的难度，但 doc/code 冲突弥补了这一点。

**本机运行**

- `JAVA_HOME` 指向 JDK 21 后 `mvnw -DskipTests compile` 失败（插件解析 401）。
- 若要作为试点，建议第 0 个 SDD change 就是“构建现代化”：升级 parent 到 Spring Boot 2.7/3.x、Spock 2/Groovy 3、HATEOAS/JDK 基线，再跑测试；这本身是一个很好的受控变更，但会增加 0.5–1 天准备成本（**推断**）。

### 5. spring-projects/spring-petclinic（干净基线 / 对照组）

**事实卡**

- Java 17 toolchain；Spring Boot 4.2.0；Spring MVC/Thymeleaf、Spring Data JPA；H2 默认，MySQL/PostgreSQL profile；MySQL 集成测试用 Testcontainers，Postgres 用 Docker Compose。
- Maven wrapper 3.9.16 + Gradle wrapper 9.5.1；单模块；30 个 main Java 文件 / 1,644 LOC；20 个 test 源文件 / 2,012 LOC。
- 文档：README 116 行，运行、数据库、测试说明完整；无 OpenAPI（HTML MVC 应用）。
- 本机 `mvnw test`：**BUILD SUCCESS**，81 个测试、0 failure、4 skipped（跳过的是需要 Docker 的 MySQL/Postgres 集成测试）。
- 官方 Spring 示例，9,684 stars，Apache-2.0。

**可测试的业务规则**

1. Owner 电话必须是 10 位数字（`@Pattern("\\d{10}")`）。
2. 宠物名必填且不超过 30 字符；新建宠物必须有 type；出生日期必填（`PetValidator`）。
3. 就诊描述必填、最长 255；`Visit` 默认日期为明天（`Visit` 构造函数）。
4. `Owner.addPet` 按 id 去重/替换已有宠物，宠物按 name 排序（`Owner`）。
5. Owner 按 lastName 前缀搜索，分页大小 5；Vet 列表分页大小 5（`OwnerController`、`VetController`）。
6. 兽医 specialty 多对多；Vet 资源端点返回全部兽医（`Vet`、`Vets`）。

**为什么适合 / 风险**

- 适合：最干净、最稳定的对照基线；构建/测试在 JDK 21 上直接通过，适合校准 sdd-ready 的 bootstrap、INDEX、QUALITY、AUTONOMY 输出；领域规则少而清晰，便于验证“不要过度文档化”。
- 风险：官方 sample，领域偏薄、CRUD 味重；Spring Boot 4.2 很新；Gradle 使用 Java 17 toolchain（本机只有 21 时可能需要 toolchain 下载，Maven wrapper 无此问题）；无 API spec；隐式规则少，不适合作为“复杂领域”主试点。

## 推荐试点顺序

### 第 1 站：1chz/realworld-java21-springboot3（1–2 天）

**目标**：验证 sdd-ready 的最小闭环——从 README + OpenAPI + 代码生成 PROJECT/DOMAIN/ARCHITECTURE/QUALITY，再完成一个小的 spec-driven 变更。

**建议首个变更**：为文章标题/描述/正文补 Bean Validation 长度约束，或统一 slug 冲突处理（当前只有标题唯一性，slug 直接由标题生成，冲突时依赖 DB 约束）。这能测试“README 说未做输入校验”与 OpenAPI schema 之间的差异。

**退出标准**：`./gradlew test` 绿；生成的 docs 每个非显然结论有文件锚点；一个 PR 经独立 verify 通过。

### 第 2 站：eclipse-ee4j/cargotracker（3–5 天）

**目标**：验证 legacy/Jakarta EE 仓库的上下文推断，尤其是“产品文档薄、规则藏在聚合/值对象里”的情况。

**建议首个变更**：在 `HandlingEventFactory`/`HandlingEvent` 层补一个明确校验（例如 LOAD/UNLOAD 缺 voyage、CLAIM 不在最终目的地），或为 `RouteSpecification` 增加“到达日等于 deadline 是否允许”的显式决策。用领域单测验证，不依赖完整 Arquillian。

**退出标准**：能仅凭代码+README 推断聚合边界和不变量；至少 3 条规则有测试锚点；`mvnw -DskipTests package` 保持绿。

### 第 3 站：mohamed20o03/hotel-booking-system（3–5 天）

**目标**：验证“丰富领域 + 并发/状态机”场景下的自主变更；这是最接近真实业务的一站。

**建议首个变更**：hold 过期与支付竞态（`@Version` + `HoldExpirySweeper`），或 add-on 价格冻结/退款规则。测试需要 Docker（PostgreSQL + Redis Testcontainers）。

**决策门**：如果试点环境不能跑 Docker，或不能接受 1-star 新项目的社区风险，则把第 3 站换成 **Library**，但先完成 POM 现代化；把“修构建”作为第 0 个 SDD change。Library 的领域语料和 doc/code 冲突更适合测试证据分级，但不具备开箱可跑性。

### 对照站：spring-petclinic（0.5–1 天）

**目标**：作为“干净基线”对照，校准 sdd-ready 在文档/测试都很好时是否会过度生成；建议只做 bootstrap + audit，不安排复杂业务变更。

## 本机运行记录（JDK 21.0.6，无全局 Maven/Gradle）

| 仓库 | 命令 | 结果 |
|---|---|---|
| 1chz | `gradlew.bat test`（wrapper 8.5） | 8.5 分发包下载停滞；改用本机 Gradle 8.10 + 临时 init script 补 `junit-platform-launcher` 后 **BUILD SUCCESSFUL**（15 tasks） |
| Cargo | `mvnw.cmd -DskipTests package` | **BUILD SUCCESS**（1:56，WAR 生成） |
| Hotel | `mvnw.cmd -DskipTests package` | **BUILD SUCCESS**（1:07，可执行 JAR 生成） |
| Library | `mvnw.cmd -DskipTests compile` | **BUILD FAILURE**：`spring-boot-maven-plugin:2.2.0.M6` 解析 401 |
| PetClinic | `mvnw.cmd test` | **BUILD SUCCESS**：81 tests，0 failures，4 skipped |

> 说明：1chz 的本地验证使用了临时 init script（未改仓库）；由于 wrapper 8.5 未下载完成，不能声称“仓库默认 `./gradlew test` 在 8.5 下必过”。Cargo/Hotel 的测试未全量运行，分别受 Payara 和 Docker 限制；相关结论标记为 **UNVERIFIED**。

## 主要取舍

- **最容易被 sdd-ready 消化**：1chz（小、现代、OpenAPI、测试快）。
- **最能暴露 legacy 问题**：Cargo（Jakarta EE、WAR、Arquillian、规则隐式）。
- **最丰富的业务规则**：Hotel（状态机/库存/定价/支付）与 Library（借阅政策/文档冲突）；前者可构建但测试需 Docker、社区弱，后者语料强但构建坏。
- **最稳的对照**：PetClinic。

## 来源（均 2026-11-28 访问）

1. 1chz/realworld-java21-springboot3 — <https://github.com/1chz/realworld-java21-springboot3>；OpenAPI — <https://github.com/1chz/realworld-java21-springboot3/blob/main/api-docs/openapi.yaml>；ReDoc — <https://1chz.github.io/realworld-java21-springboot3>
2. eclipse-ee4j/cargotracker — <https://github.com/eclipse-ee4j/cargotracker>；项目站 — <https://eclipse-ee4j.github.io/cargotracker/>
3. mohamed20o03/hotel-booking-system — <https://github.com/mohamed20o03/hotel-booking-system>；架构 — <https://github.com/mohamed20o03/hotel-booking-system/blob/main/docs/ARCHITECTURE.md>；API — <https://github.com/mohamed20o03/hotel-booking-system/blob/main/docs/API.md>
4. ddd-by-examples/library — <https://github.com/ddd-by-examples/library>；领域描述 — <https://github.com/ddd-by-examples/library#domain-description>；逾期策略代码 — <https://github.com/ddd-by-examples/library/blob/master/src/main/java/io/pillopl/library/lending/patron/model/PlacingOnHoldPolicy.java>
5. spring-projects/spring-petclinic — <https://github.com/spring-projects/spring-petclinic>
6. RealWorld 规范 — <https://github.com/gothinkster/realworld>
7. GitHub REST API（stars/license/default_branch/pushed_at）— <https://docs.github.com/en/rest/repos/repos>
