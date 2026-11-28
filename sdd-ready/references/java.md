# Java adapter

`sdd-ready` stays language-agnostic; this file covers the Java-first path. Default is **stdlib + regex + optional `rg`/`ctags`**. Do not require JavaParser or tree-sitter.

## Contents

- [Inventory](#inventory)
- [Index level](#index-level)
- [Evidence priority](#evidence-priority)
- [Spring hints](#spring-hints)
- [Jakarta EE hints](#jakarta-ee-hints)
- [Anchors](#anchors)
- [Rules](#rules)
- [Pilot notes](#pilot-notes)

## Inventory

Detect:

- Build: `pom.xml`, `build.gradle`, `build.gradle.kts`, `settings.gradle`, `settings.gradle.kts`.
- Wrappers: `mvnw`, `mvnw.cmd`, `gradlew`, `gradlew.bat`. Prefer wrappers over global `mvn`/`gradle`.
- Java version: `maven.compiler.release`, `<java.version>`, `<source>`, `sourceCompatibility`, `JavaLanguageVersion`.
- Modules: `<modules>` in `pom.xml`; `include(...)` in Gradle settings.
- Frameworks: Spring Boot (`spring-boot-starter`, `@SpringBootApplication`), Jakarta EE (`jakarta.*`, `@Stateless`, `@Path`), Quarkus, Micronaut.
- Runtime: H2/PostgreSQL/MySQL, Redis, Testcontainers, Docker Compose, Payara/Arquillian.
- Tests: `src/test/java`, `*Test.java`, `*IT.java`, Spock/Groovy, JUnit 5.
- Commands: `./mvnw test`, `./mvnw -DskipTests package`, `./gradlew test`, `./gradlew build`.
- Docs: README, `docs/`, OpenAPI (`openapi.yaml`, `swagger.json`), Postman.

When a core template shows the neutral `src/**` and `tests/**` defaults, map them for Java to:

- Production: `src/main/java/**`, `src/main/resources/**`, `src/main/webapp/**`.
- Tests and fixtures: `src/test/java/**`, `src/test/resources/**`.
- Build files: `pom.xml`, `build.gradle`, `build.gradle.kts`, plus the module path in a multi-module build.

`-DskipTests package` compiles main + test code and packages, but does not run tests. Record whether `test` actually ran or is `UNVERIFIED`; never write "tests pass" from a skip-tests build. A `test` run that executes zero tests, or only starts a Spring context, is not behavior verification. A full test run that fails only on a missing local prerequisite (Payara, Docker, port) is `UNVERIFIED` for behavior, but the prerequisite itself is a documented verification gap.

Record Build & runtime under Verification/Architecture: wrapper, JDK, DB/containers, build/test/run commands, known limits.

Locale/encoding/timezone traps: `DateTimeFormatter.ofPattern(...)` without an explicit `Locale`/`ZoneId`, `String.format`, default charset, and localized AM/PM markers make payload parsing environment-dependent. Record the runtime locale/zone and whether public payloads use ISO 8601 or localized strings; a payload that only works on an English host is a contract gap.

## Index level

Index navigation facts, not method bodies:

- Packages and module boundaries.
- Controllers/REST resources and endpoints (`@RestController`, `@RequestMapping`, `@Path`).
- Services/use cases and public methods.
- Entities/aggregates (`@Entity`, `@Table`), value objects, enums.
- Repositories (`@Repository`, `JpaRepository`, Spring Data interfaces).
- Config (`@Configuration`, `application.yml`, `application.properties`).
- Migrations (`db/migration`, Flyway/Liquibase).
- Tests and fixtures.
- Key annotations (`@Transactional`, `@PreAuthorize`, `@Valid`, `@Version`, `@Lock`).

Do not write "this method does X" prose. Use `path#symbol` anchors and let the agent read the code.

## Evidence priority

1. Code + tests.
2. ADRs / architecture docs.
3. README / API specs.
4. Comments / commit messages.
5. Inference from naming/patterns.

If README and code conflict, record the conflict. Example: a library README says "more than two overdue checkouts" while code uses `>= 2`; that is a real `UNKNOWNS`/gap, not something to silently resolve.

## Spring hints

- `@RestController` + `@RequestMapping`/`@GetMapping` → endpoint map.
- `@Service`/`@Component` → application services.
- `@Entity`/`@Table` → domain entities.
- `@Repository`/`JpaRepository` → persistence.
- `@Transactional` → transaction boundaries; note propagation/isolation if explicit.
- `@PreAuthorize`/`@Secured`/`@RolesAllowed`/`@PermitAll`/`@DenyAll` → permission rules; find the enabling mechanism (`@EnableMethodSecurity`, `@EnableGlobalMethodSecurity`, `web.xml` `<security-constraint>`, `@ServletSecurity`) before calling an annotation a no-op.
- `SecurityFilterChain`, `WebSecurityConfigurerAdapter`, multiple chains, `permitAll`, `AuthenticationEntryPoint`/`AccessDeniedHandler`, `PasswordEncoder` → existing access policy, 401/403 behavior, credential convention.
- `spring-boot-starter-data-rest` / `spring-boot-starter-actuator` / static resources → possible auto-exposed surface not visible in hand-written controllers; inventory or mark runtime exposure `UNVERIFIED`.
- `@Version`/`@Lock` → concurrency rules.
- `application.yml`/`application.properties` → profiles, DB, external services.
- `src/test/resources` → fixtures/containers.

## Jakarta EE hints

- `@Stateless`/`@Stateful`/`@Singleton` → components.
- `@Entity`/`@Table` → entities.
- `@Path`/`@GET`/`@POST` → REST resources.
- `@Inject`/`@EJB` → dependencies.
- `@RolesAllowed`/`@PermitAll`/`@DenyAll`, `@ServletSecurity`, `web.xml` `<security-constraint>`/`<login-config>`, `@Remote` → access policy; pin `javax.annotation.security` vs `jakarta.annotation.security` from the EE baseline.
- `web.xml`/`beans.xml`/`persistence.xml` → runtime configuration.
- Arquillian/Payara → heavy integration tests; record as a verification limit, not a failure.

## Anchors

Use repo-relative paths and symbols:

```text
src/main/java/com/acme/billing/RefundPolicy.java#refund
src/test/java/com/acme/billing/RefundPolicyTest.java#refundWithin30Days
```

Prefer symbols over line numbers. Line numbers drift after refactors.

## Rules

- No parser dependency; use regex/glob and read code on demand.
- `rg`/`ctags` optional; if absent, use `grep`/`git grep`/stdlib.
- Do not index generated sources, `target/`, `build/`, vendored code.
- Do not infer business rules from class names alone; require a code/test anchor.
- Record "no test" explicitly; do not assume coverage.
- For legacy code, mark rules `inferred` until a test/ADR confirms them.
- Before classifying a security change, grep for existing security configuration/annotations and cite the anchor. If method security is active, a local annotation is not a no-op; if it is absent, do not assume annotations are enforced.

## Pilot notes

- `eclipse-ee4j/cargotracker`: legacy Jakarta EE; domain rules in aggregates/value objects; `mvnw -DskipTests package` works; full tests need Payara/Arquillian.
- `1chz/realworld-java21-springboot3`: Spring Boot 3 + OpenAPI; Gradle wrapper; good modern control.
- `mohamed20o03/hotel-booking-system`: Spring Boot 4.1; rich booking/inventory/pricing rules; tests need Docker/Testcontainers.
- `ddd-by-examples/library`: best doc/code conflict corpus; build needs POM modernization.
- `spring-petclinic`: clean baseline; thin domain; useful as a "do not over-document" control.
