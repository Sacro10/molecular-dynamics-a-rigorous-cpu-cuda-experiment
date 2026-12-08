# Measured results

Smoke only. Values are mean ± sample SD across replica means; frames are not independent replicates.

| Platform | K | n | Cα RMSD (nm) | Heavy Rg (nm) | H bonds | Potential (kJ/mol) | Measured K | ns/day | Setup (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CPU | 300 | 3 | 0.05438 ± 0.0007 | 1.188 ± 0.0055 | 67 ± 3.5 | -2.217e+05 ± 2.8e+04 | 343.3 ± 1.5e+02 | 3.687 ± 1.2 | 0.412 ± 0.022 |
| CPU | 330 | 3 | 0.05539 ± 0.0021 | 1.191 ± 0.0046 | 67.73 ± 0.32 | -2.346e+05 ± 8.9e+02 | 274.2 ± 4 | 5.549 ± 1.6 | 0.456 ± 0.19 |
| CUDA | — | 0 | Pending | Pending | Pending | Pending | Pending | Pending | Pending |

Physical screening: 5/6 runs passed. See per-run checks.json.

Timing intervals include synchronization. Smoke timings are short and noisy. This table does not calculate CPU/GPU speedup.
