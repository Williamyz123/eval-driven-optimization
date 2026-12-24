# Node: [node-name]

> Parent: `[parent-node]`  
> Transform: `[+ minimal delta vs parent]`  
> Status: `[📦 anchor / ⭐ frontier / mid-node]`  
> Verification: `[full N-item × M-run mean]`  
> Evidence: `[experiments/<exp-dir>/ or findings/<file>.md]`

*Create this file only for nodes with parameter sweeps or deep diagnostics. Plain intermediate nodes only need a row in `optimization/README.md`.*

## Summary Metrics

| Node | Precision | Recall | F1 | TP | FP | FN | TN | Cost / 1k | p95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `[parent-node]` | .. | .. | .. | .. | .. | .. | .. | .. | .. |
| **`[node-name]`** | .. | .. | .. | .. | .. | .. | .. | .. | .. |

## Parameter Sweep

### `[parameter-name]` (`[range]`)

| Value | Precision | Recall | F1 | Escalation % | Notes |
|---:|---:|---:|---:|---:|---|
| .. | .. | .. | .. | .. | .. |

Key takeaway: `[monotonic plateau / inverted-U / chosen knee and why]`

![parameter sweep](assets/node-param-sweep.png)

*Generated with `python3 scripts/plot_sweep.py <sweep.json> -o optimization/nodes/assets/node-param-sweep.png`.*

## Diagnostics & Caveats

- `[failure pattern observed, sampling variance, excluded-row stress result, OOD buffer]`

## Change History

- YYYY-MM-DD: `[added sweep / diagnostic summary]`
