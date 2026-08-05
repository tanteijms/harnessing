# 通用 Harness 研究迭代 v1

日期：2026-08-06

## 1. 这一轮的结论

现在我对这条线的判断更明确了：

> 通用 harness 不应该被写成“又一个 agent framework”，而应该被写成一个可分层、可审计、可优化、可迁移的 runtime policy system。

更具体地说，通用 harness 需要拆成两层：

1. deterministic control plane
2. runtime execution / policy plane

这样写的好处是：

- 结构更清楚。
- 安全 / provenance / 供给链 / 权限不再和执行逻辑混在一起。
- 论文更容易把创新点从“工程堆料”里拎出来。

## 2. 最新补读的论文把边界写得更清楚了

这轮最有用的新材料不是“又多了几个 harness 系统”，而是出现了一组很一致的分层信号：

- `A Survey on Agent System and Harness Design`：把 runtime infrastructure 直接当成一等对象，并把 harness 拆成耦合层。
- `Scaling the Harness in Agentic AI`：harness 自己也有 scaling bottleneck，不只是 model scaling。
- `The Harness Effect`：编排方式本身会决定 token budget 和 cost。
- `Deterministic Control Plane for LLM Coding Agents`：治理面应该是 deterministic 的，配置、权限、phase gate、approval 都要可控。
- `CAVA`：把 heterogeneous agent activity 统一成 canonical action object / runtime semantics。
- `Proof-Carrying Agent Actions`：高风险动作应该带证据、带检查点、带可验证执行语义。
- `Harnessing Embodied Agents`：policy compliance 和 safety 不是附录，是 runtime governance。
- `Harness-MU`：multi-user 场景下，安全治理、worker 并行、权限边界和执行分离要被单独设计。
- `MUSE`：多模态 agent 也需要统一 harness，且要有结构化执行、确定性验证和 recovery。
- `VeRO`：evaluation harness 本身可以成为优化 agent 的实验台，说明 harness 既是被测对象，也是优化对象。

这组论文加在一起，意味着我们的论文边界可以更狠一点：

> 不只是“harness 会影响分数”，而是“harness 需要分成治理面和执行面，并且其动作语义、证据和验证都应该是可携带、可回放、可优化的”。

## 3. 我现在更想写成什么样

### 3.1 论文主张

固定 model / task / environment / budget，把 harness 显式化之后，测量：

- sensitivity
- transfer
- cost
- latency
- safety / provenance
- verification / recovery

### 3.2 设计主轴

1. Control plane
   - permissions
   - phase gates
   - approval / audit
   - supply chain / configuration versioning
   - action certificates

2. Runtime plane
   - context compiler
   - tool contracts
   - verifier / monitor
   - recovery / clarification
   - scheduler / speculation
   - provenance-aware gating

3. Trace plane
   - replayable traces
   - state hashes
   - failure attribution
   - branch / rollback / evidence package

## 4. 现在的创新点怎么收

### 4.1 Harness Sensitivity

同一个模型，只换 harness，结果差多少。

这仍然是我们最核心的 hidden-variable 论点。

### 4.2 Harness Transfer

在源任务上调出来的 runtime policy，能不能迁移到别的模型 / 任务 / 环境。

这能把 harness 从“经验配置”变成“可迁移 policy”。

### 4.3 Proof-carrying action semantics

现在我觉得这是一个很值得往前推的创新点。

高风险动作不只是被拦：

- 要么带证据放行。
- 要么带证据拒绝。
- 要么带证据要求澄清。

这个方向和 `PCAA` / `CAVA` 很契合，也和我们现有的 contract / verifier / recovery 逻辑天然兼容。

### 4.4 Cost-aware harness scaling

`The Harness Effect` 和 `Scaling the Harness in Agentic AI` 提醒我们：

- harness 本身就是一个规模化对象。
- orchestrator、context policy、worker topology、verification timing 都会改变 cost。

所以论文不能只报 success rate，必须把 cost / token / latency 作为第一类指标。

## 5. 当前开发怎么对上这个设计

这次我已经把 backbone 这一层从“只做 action ranking”推进成了“把 verification contract 喂给排序器”。

现在代码里已经有：

- contract-aware backbone prompt
- verification_goal threading
- postcondition hint pass-through
- 更完整的 test coverage

本地测试：

```text
python3 -m unittest discover -s tests
Ran 11 tests
OK
```

最新 contract-aware backbone benchmark v3：

- H0 = 0.4
- H1 = 0.6
- H2 = 0.8
- H3 = 0.8
- postcondition failures = 0

我的解读是：

- `postcondition_recovery` 这个老短板已经被 contract-aware prompt 压下去了。
- 但小 benchmark 仍然噪声很大，H3 还没有稳定地压过 H2。
- 这说明下一步不能只继续加 prompt，而要把 control plane / action certificate / evaluation harness 一起做成体系。

## 6. 下一步我准备怎么做

1. 把 `proof-carrying action` 做成 runtime gate 的显式格式。
2. 继续把 H0-H4 对齐到真实 benchmark 小切片：
   - SWE-bench Lite
   - tau-bench
   - MCPMark / MCP-Bench subset
3. 给 trace schema 补上 control plane 字段：
   - approval
   - policy version
   - certificate
   - provenance
4. 看 contract-aware ranking 在更真实任务上能不能保住 transfer。
5. 继续补 `VeRO` / `Harness-MU` / `MUSE` / `Deterministic Control Plane` 这条线的实现细节。

## 7. 一句话收尾

我现在更倾向于把这条论文线写成：

> Universal harness = deterministic control plane + runtime policy plane + replayable traces + proof-carrying actions.

这个版本比“通用 framework”更像论文，也更像能做出来的系统。
