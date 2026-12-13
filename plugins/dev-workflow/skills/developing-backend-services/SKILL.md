---
name: developing-backend-services
description: 后端微服务功能开发打法。当用户要求在微服务工程中新增或修改功能、创建 CRUD、添加 REST 接口、实现业务规则、或提到分层与持久化时使用。框架特定约定（基类、包路径、starter 坐标）走对应框架层规则。
---

# 后端微服务功能开发

> **范围声明**：本技能是**通用后端开发方法论**，不含任何事业部或产品线的工程路径、
> 父 POM 坐标、样板类名。框架特定约定（spore 的四层基类、esmp 的 starter 套件等）
> 走对应的**框架层规则**与**项目层规则**，本文件只写「怎么把一个后端功能做对」的通用打法。
> 若目标工程使用 spore 框架，必须同时加载 `framework/spore-ddd-layers.md`。

## 开发前必须加载

1. `universal/general-coding.md`（`CODE-0xx`）—— 语言无关编码红线
2. `framework/company-coding-standards.md`（`COR-0xx`）—— 公司研发规范红线，Java 后端恒加载，不得放宽
3. `domain/java-backend.md`（`JAVA-0xx`）—— Java 语言约束；Python（Django）工程改读 `domain/python-backend.md`（`PY-0xx`）
4. 框架层规则（若目标工程使用特定框架，如 spore → `framework/spore-ddd-layers.md`）
5. `workflow/unit-testing.md`（`TEST-0xx`）—— 测试口径
6. `universal/security-compliance.md`（`SEC-0xx`）—— 安全合规
7. 项目层规则（若项目有专属约定，如包路径、starter 坐标）

## 开发前五步（必做）

1. **确认目标模块与业务域**：未指定时问用户，或按项目 `CLAUDE.md` / `AGENTS.md`（如存在，可选运行时输入）
   声明的默认路径；**不写死任何具体工程名**。
2. **Grep 同名或相似实体**：优先扩展而非新建（另见 `CODE-001`）。
3. **阅读同域已有代码**：对齐命名、包路径、继承方式、异常与日志风格。
4. **确认框架基线**：目标工程是 DDD 四层还是 MVC 单层？两者不可混用
   （另见 `FW-041`）。
5. **确认规范入口**：加载项目声明的研发规范技能，确认分支策略与提交格式。

## 新实体脚手架（DDD 四层通用形态）

以实体 `Foo` 为例，最小文件集（**按目标框架的包路径调整**）：

```
domain/{module}/model/entity/FooDO.java
domain/{module}/model/convert/FooDomainConvertor.java   ← DO↔PO 转换器，必建
ui/dto/FooDTO.java
app/convert/FooAppConvertor.java                        ← DTO↔DO 转换器，必建
infra/dao/po/FooPO.java
infra/dao/FooMapper.java
domain/{module}/repository/IFooRepository.java
infra/repository/FooRepositoryImpl.java
domain/{module}/service/business/IFooDomainService.java
domain/{module}/service/business/impl/FooDomainServiceImpl.java
app/service/IFooAppService.java
app/service/impl/FooAppServiceImpl.java
ui/{module}/FooUi.java
resources/db/.../*.groovy（或其他迁移脚本，新表时）
```

**通用要点**（框架差异见框架层规则）：

- `SVC-001` **转换器必建**：DO↔PO 与 DTO↔DO 两类转换器必须同批交付。
  多数框架的转换器依赖 **Spring 注册 + 精确类型名匹配**，漏建或转子类会在运行期报错
  （详见 `FW-018`～`FW-023`）。
- `SVC-002` **不绕过基类**：CRUD 能力优先继承框架泛型基类，不重复实现
  save / list / getById / remove 等（另见 `FW-013`）。
- `SVC-003` **不手写大量 setter**：实体间转换用转换器，保持字段镜像。
- `SVC-004` **新表同步迁移脚本**：数据表变更必须同时产出版本化迁移脚本
  （如 Liquibase groovy），禁止只落 SQL 文件或只写 DDL 说明（另见 `JAVA-008`）。
- `SVC-005` **禁止在代码中内联完全限定类名**：一律 import 后用简单类名；
  同名冲突时才允许 FQN 并注释说明（另见 `CODE-016`）。

## 分层职责决策

| 场景 | 实现位置 |
|---|---|
| 纯 CRUD | DomainServiceImpl 可为空，AppServiceImpl 继承即可 |
| 复杂业务规则 | DomainServiceImpl |
| 跨服务调用 / 编排 | AppServiceImpl + Feign（或对应客户端） |
| 文件上传下载 | Ui 接收，AppService 处理 |
| 分页查询 | Ui 用基类分页方法，AppService 调 `page()` |
| 防重复提交 | Ui 方法加框架防重注解 |

## 禁止事项

- 禁止在代码中内联完全限定类名（FQN）。
- 禁止 Domain DO 添加 Spring 原型 Bean 注解。
- 禁止 UI 层写业务逻辑或注入 Repository / Mapper。
- 禁止绕过框架基类手写 CRUD。
- 禁止 Domain 层依赖 UI DTO / Params。
- 禁止引入与目标工程已有能力重复的依赖。
- 禁止涉及 Starter 时跳过 `/developing-spring-starters`。
- 禁止涉及缺陷时跳过复现、根因分析与回归验证。
- 禁止涉及依赖清单时跳过依赖检索、BOM / scope / optional 检查。

## 验证

```bash
mvn -pl <module> -am test      # 优先
mvn -pl <module> -am compile   # 环境不足时至少编译
```

项目若有专属验收脚本（如 DDD 结构校验），按项目层规则执行。

## 改完必跑：FQN 内联检查

```bash
python ${CLAUDE_PLUGIN_ROOT}/tools/check-fqn.py <改动的文件或模块目录>
```

须按 `CODE-016` 执行机械校验，并依据退出码处置。

判定分级：

| 级别 | 含义 | 处理 |
|---|---|---|
| **ERROR** | 该包已 import 过（或该类已 import）却仍写全名——纯冗余 | **必须改**：补 import 后用简单名 |
| **WARN** | 该包未 import 且简单名未被占用 | 建议改：补 import 后用简单名 |
| **INFO** | 简单名已被其他包占用 | **豁免**，写全名确有必要 |

退出码 `1` = 有 ERROR（必须修），`0` = 通过。

若检查报出 ERROR 而你确实认为该写法合理，先确认是否属于同名冲突场景——
若是，属 INFO 而非 ERROR，说明检测器需要补充豁免规则，不要直接忽略。

