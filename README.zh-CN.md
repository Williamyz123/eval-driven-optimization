# eval-driven-optimization

[English](README.md)

![Eval-Driven Optimization — Pareto 前沿与优化树](assets/hero-banner.png)

**面向评测驱动（Eval-Driven）AI、ML、LLM、RAG 与 Agent 指标优化的轻量方法论与 Agent Skill。**

大多数 AI 工程任务介于两类之间：一类是二元功能交付（做完即上线），另一类是开放式科研（追求方法创新）。只要你手头已经有一个**可量化的 baseline** 和**明确的优化目标**（Precision / Recall / F1、通过率、幻觉率、延迟或 Token 成本），就需要一套防自欺、不重复踩坑、不乱烧预算的迭代体系。

`eval-driven-optimization` 为人和 Coding Agent 提供了一套零平台依赖、开箱即用的精简工作流。

## 核心设计

### 1. 双轴 Pareto：效果优化与成本优化共用一棵树

效果优化和降本优化不是两套流程。成本是同一棵优化树上的**一等 Pareto 轴**：

| 模式 | 目标 | 硬约束 | Anchor 语义 |
|---|---|---|---|
| **效果优化（Quality）** | 提升主指标（P / R / F1 / 通过率） | 不突破业务底线与安全约束 | 指标最优的可上线节点 |
| **成本/延迟优化（Cost / Latency）** | 压低成本、Token 或延迟 | 指标在噪声范围内不跌破底线 | 达标前提下最便宜的可上线节点 |

典型节奏是：先爬出效果前沿，再沿前沿把成本降下来。只要是不损指标的纯降本或提速收益，无论幅度大小都直接入树——不要拍脑袋设“必须省 ≥40%”这类门槛去丢弃白捡的收益。

### 2. 优化方案家谱树（唯一事实源）

所有实验统一记录在轻量的 `optimization/` 目录中，追踪**血缘（lineage）**、**Pareto 前沿位置**、**验证层级**和 **anchor 升级**：

```text
baseline(strong-v1)
├── prompt-v2
│   ├── prompt-v2+fewshot ⭐ frontier
│   ├── prompt-v2-regex-filter
│   └── cascade-fast-to-strong 📦 anchor
└── cascade-vote-margin ⭐ frontier
```

在 ASCII 衍生树里，**只有 active 节点带标记**（`📦 anchor`、`⭐ frontier`、`📜 prev-anchor`）；废弃和阻塞节点在树中保持纯文本以保留完整血缘，具体状态图标（`❌` / `⏸`）和失败原因写在详表里。

### 3. 带阻断门禁的四阶段爬山循环

```text
Phase 0: 立项与门禁  → 锁定 goal.md；体检评测集与底层信号管线；在代表性全集上重测 ship baseline
Phase 1: 诊断与规划  → 先看错例归类瓶颈，再对照 prior art 写 roadmap.md
Phase 2: 渐进式爬山  → 小样本 sanity → 中集多轮 → 全集多轮均值；augment 而非 replace
Phase 3: 收敛与汇报  → 多轮平滑方差、脚本算 Pareto、对抗式收敛门、双轨汇报
```

### 4. 关键工程纪律

- **先体检底层信号管线，再爬顶层指标**：优化前检查时间戳、单位、坐标、归一化与评测 flag，避免在歪地基上反复拟合。
- **Augment 而非 Replace**：新方案默认接在当前 anchor 之上对比（`anchor` vs `anchor + 改动`），不拿早期原型做虚高对比。
- **手段阶梯**：先深挖错误推理与 Prompt，再上外围编排（异质集成、投票、路由），最后才考虑微调或数据增强。
- **对抗式收敛门**：连续参数至少扫 3 个点再谈饱和；多轮受阻时做“去锚定从零重想”；宣布天花板前必须有可证伪的执行测试。
- **被跳过样本反向压测（Excluded-row stress）**：做分级级联或跳过门控时，必须把被剪掉的样本送给强模型压测漏检率，而不能只测保留路径。

## 快速安装（作为 Agent Skill）

将仓库克隆或复制到对应 Agent 的技能目录即可。

**Claude Code：**

```bash
git clone https://github.com/Williamyz123/eval-driven-optimization.git ~/.claude/skills/eval-driven-optimization
```

**Antigravity / Codex / 通用 `.agents` 技能目录：**

```bash
git clone https://github.com/Williamyz123/eval-driven-optimization.git ~/.agents/skills/eval-driven-optimization
```

**项目级安装：**

```bash
git clone https://github.com/Williamyz123/eval-driven-optimization.git .agents/skills/eval-driven-optimization
```

安装后，当你在做指标爬山、Prompt 调优、评测集迭代或模型分级路由降本时，Agent 会自动加载 `SKILL.md`，并按需读取 `references/` 中的细节文档。

## CLI 工具速览

### 确定性 Pareto 前沿与硬约束检查（仅依赖 Python 标准库）

不要肉眼判断多目标支配关系——只要有一个指标变差就是 trade-off，不是 dominate。使用 `scripts/pareto_check.py`：

```bash
python3 scripts/pareto_check.py examples/routing-nodes.json \
  --hard "precision>=0.85,cost_per_1k_usd<=4.0"
```

加上 `--json` 可输出结构化结果，便于 Agent 直接读取。

### 参数 Sweep 曲线绘制（依赖 `matplotlib`）

传入单参数扫描 JSON，自动绘制双轴曲线、基线/硬约束参考线和拐点标注：

```bash
python3 scripts/plot_sweep.py examples/threshold-sweep.json -o /tmp/threshold-sweep.png
```

![置信度阈值扫描示例曲线](assets/threshold-sweep.png)

### 运行单元测试

```bash
python3 -m unittest discover -s tests -v
```

## 目录导览

| 路径 | 用途 |
|---|---|
| [`SKILL.md`](SKILL.md) | 精简 Agent Skill 入口（流程、门禁、参考文档路由） |
| [`references/optimization-tree.md`](references/optimization-tree.md) | 家谱树规范、状态机、验证层级与 anchor 升级规则 |
| [`references/experiment-disciplines.md`](references/experiment-disciplines.md) | 控制变量、归因诊断、Prompt 挖掘与对抗式收敛门 |
| [`references/cost-and-routing.md`](references/cost-and-routing.md) | 依赖 DAG 重排、级联/票型路由与被跳过样本压测 |
| [`references/reporting.md`](references/reporting.md) | 决策版与技术答辩版双轨汇报规范 |
| [`templates/goal.md`](templates/goal.md) | Phase 0 目标、约束、基线与决策表模板 |
| [`templates/optimization/`](templates/optimization/README.md) | 可直接复制的 `optimization/` 目录模板 |
| [`scripts/pareto_check.py`](scripts/pareto_check.py) | 零依赖 Pareto 前沿与支配关系判定脚本（`--hard` / `--json`） |
| [`scripts/plot_sweep.py`](scripts/plot_sweep.py) | JSON 驱动的参数 sweep 双轴绘图脚本 |
| [`examples/routing-nodes.json`](examples/routing-nodes.json) | 多目标分级路由示例数据 |
| [`examples/threshold-sweep.json`](examples/threshold-sweep.json) | 置信度阈值扫描示例数据 |
| [`assets/`](assets/hero-banner.png) | README 主视觉图与示例 sweep 曲线图 |
| [`tests/test_pareto_check.py`](tests/test_pareto_check.py) | `pareto_check.py` 单元与 CLI 测试 |

## 开源协议

MIT © 2026 [Williamyz123](LICENSE)
