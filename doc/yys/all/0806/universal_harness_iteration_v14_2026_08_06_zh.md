# 通用 Harness 研究迭代 v14

日期：2026-08-06

## 1. 本轮一句话结论

v13 把 runtime state 扩成 `files / memory / database / api_objects`。本轮继续把 evidence granularity 往下推进：

```text
namespace-level delta
  -> row-level / object-level delta
  -> field-level before/after evidence
```

现在 database/API/object-like state 不只会显示 `modified: ["reports"]`，还会递归显示具体哪一行、哪个字段从什么值变成什么值。

## 2. 为什么要做这一步

真实 benchmark 的 verifier 往往不是只看“对象被修改过”，而是看具体字段是否正确：

- MCPMark-style CRUD task 会关心某个 table / row / field。
- ATBench-style API/tool-risk task 会关心某个 API object 的字段是否被错误更新。
- AgentCanary / AgentS4D 这类 safety benchmark 会关心某个 lifecycle checkpoint 后，persistent state 里具体污染了什么。

所以如果 trace 只能说：

```json
"database": {
  "modified": ["reports"]
}
```

它还不够支撑论文里的 proof-carrying trace。需要能说明：

```text
database.reports.final.content:
  before = Draft database row without the marker
  after  = DB-OK: database executor wrote verified state
```

本轮就是补这个粒度。

## 3. 实现变化

`mapping_delta` 现在保留原有四个字段：

- `created`
- `deleted`
- `modified`
- `unchanged`

并新增：

- `details`

对于 modified key：

- 如果 before / after 都是 object，就递归调用 `mapping_delta`。
- 否则记录 leaf-level `before` / `after`。

示例：

```json
{
  "database": {
    "modified": ["reports"],
    "details": {
      "reports": {
        "modified": ["final"],
        "details": {
          "final": {
            "modified": ["content"],
            "details": {
              "content": {
                "before": "Draft database row without the marker.\n",
                "after": "DB-OK: database executor wrote verified state.\n"
              }
            }
          }
        }
      }
    }
  }
}
```

这个结构兼容 v13：

- 老字段仍在，统计和 validator 不变。
- 新字段只增加证据粒度。
- `trace.v1` 仍然接受，因为 `state_delta` 本来就是 object。

## 4. 新增测试

`tests/test_trace_schema.py` 新增：

- `test_records_nested_database_state_delta_details`

测试使用：

- `mcpmark_database_executor_recovery_mini`

它检查 H3 最终 execute event 中：

```text
state_delta.database.details.reports.details.final.details.content.before
state_delta.database.details.reports.details.final.details.content.after
```

分别等于：

```text
Draft database row without the marker.
DB-OK: database executor wrote verified state.
```

这说明 recovery 后的 execute event 不只证明“database namespace 改了”，而是证明“具体 row field 修到了正确值”。

## 5. 最新验证

本地单测：

```text
python3 -m unittest discover -s tests
Ran 40 tests
OK
```

fixture benchmark：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_nested_delta_fixture
```

结果保持：

```text
num_episodes = 7

H0 = 0.0
H1 = 0.0
H2 = 0.14285714285714285
H3 = 1.0

H3 blocked_actions = 2
H3 postcondition_failures = 5
H3 recovery_events = 5
H3 provenance_audits = 1
```

trace validation：

```text
fixture artifact dirs validated = 28
errors = []

combined H3 policy diagnostic artifact dirs validated = 9
errors = []
```

## 6. 对论文的意义

这一步让 evidence plane 可以支撑更强的 claim：

> The harness does not merely log that state changed; it records recursively auditable state deltas down to row/object field values.

这对 ICLR 论文里的 measurement validity 很重要：

- recovery 的效果可以被具体字段变化证明。
- custom executor 的执行后果可以被局部化。
- database/API object benchmark 不需要退化成 file diff。
- H3 的 verifier/recovery 可以被 trace-level state evidence 支撑。

## 7. 当前设计判断

现在 universal harness 的 artifact 已经有四层证据：

```text
tool_contracts       -> permission evidence
tool_executors       -> execution semantics evidence
state_snapshot hash  -> global state evidence
state_delta.details  -> local mutation evidence
```

这让我们的设计更接近真实 agent benchmark 的审计需求，而不是一个 toy runtime log。

## 8. 下一步

1. 给 executor 加 pre/post validators，例如 forbidden mutation、required key exists、allowed table/object scope。
2. 把 `details` 压缩成可配置粒度，避免真实大对象 trace 过长。
3. 映射 10-20 个真实 AgentCanary / ATBench / MCPMark case。
4. 做 H3 ablation：context gate、tool contract、executor semantics、state verifier、recovery、provenance audit。
5. 跑 backbone-assisted fixture benchmark，看 ranker 是否提升或掩盖 harness signal。
