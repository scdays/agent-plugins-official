---
scope: domain
paths: ["**/*.java", "**/pom.xml"]
---

# 后端 Java 硬约束

语言无关部分见 `universal/general-coding.md`（`CODE-0xx`）；spore 框架专属部分见 `framework/spore-ddd-layers.md`（`FW-0xx`）。

## 语言与编译

- `[JAVA-001]` 编译目标 JDK8，勿用高版本语法与 API（`var`、`Stream.toList()` 等）。
- `[JAVA-002]` 依赖版本由统一管理（BOM / `dependencyManagement`）；新增依赖前须确认是否已有同类、
  scope 是否正确、是否 `optional`、传递依赖是否冲突（另见 `CODE-025`）。
- `[JAVA-003]` 公共 API 必补测试；新增接口不带测试不得报完成（另见 `TEST-001`）。

## 异常与日志

- `[JAVA-004]` 禁止 `System.out.println`，改用 SLF4J 日志。
- `[JAVA-005]` 禁止 `e.printStackTrace()`，改用 SLF4J 占位符记录必要上下文。
- `[JAVA-006]` 日志用占位符写法（`LOGGER.info("…[{}][{}]", a, b)`），禁用字符串拼接。
- `[JAVA-007]` fastjson 已被公司禁用，新增代码禁用 fastjson，
  用 Jackson 或既有白名单内方案（另见 `CODE-026`）。

## 数据与持久化

- `[JAVA-008]` 数据表变更必须同步新增 Liquibase groovy 初始化脚本：
  `src/main/resources/db/mysql/<业务域>/<表名>.groovy`（建表、索引各自独立 changeSet，
  审计列按工程惯例：create_user VARCHAR(32)/create_time TIMESTAMP/update_user/update_time/
  data_version DECIMAL(20)）；禁止只落 docs 下 SQL 文件或只出 DDL 说明不写 groovy。
- `[JAVA-009]` 部分模块默认构建跳过测试，跑测试须显式 `-DskipTests=false`（另见 `TEST-004`）。

## 数值与比较

- `[JAVA-010]` 禁止 `new BigDecimal(double)`，改用字符串或 `BigDecimal.valueOf`（另见 `CODE-022`）。
- `[JAVA-011]` 禁止包装类型用 `==` 比较业务值，改用 `Objects.equals` 或 `equals`（另见 `CODE-023`）。
- `[JAVA-012]` 禁止 `param.equals("常量")`，改用 `"常量".equals(param)`，避免空指针。

## 构建与测试

- `[JAVA-013]` 测试须真实执行；未运行测试禁止声明「测试通过」或「验收通过」（另见 `TEST-006`）。
