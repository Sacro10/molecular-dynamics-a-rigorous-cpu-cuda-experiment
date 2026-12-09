# Measured results

Smoke only. Values are mean ± sample SD across replica means; frames are not independent replicates.

| Platform | K | n | Cα RMSD (nm) | Heavy Rg (nm) | H bonds | Potential (kJ/mol) | Measured K | ns/day | Setup (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CPU | 300 | 3 | 0.05548 ± 0.0016 | 1.191 ± 0.0048 | 68.57 ± 0.76 | -2.381e+05 ± 5.2e+02 | 256.8 ± 0.74 | 4.267 ± 2 | 0.3551 ± 0.1 |
| CPU | 330 | 3 | 0.05539 ± 0.0021 | 1.191 ± 0.0046 | 67.73 ± 0.32 | -2.346e+05 ± 8.9e+02 | 274.2 ± 4 | 5.549 ± 1.6 | 0.456 ± 0.19 |

Scope: measured CPU results only. CUDA is an optional future extension; no GPU measurement or speedup is reported.

Physical screening: 6/6 runs passed. See per-run checks.json.

Timing intervals include synchronization. Smoke timings are short and noisy. This table does not calculate CPU/GPU speedup.

Measured temperatures have not equilibrated to the thermostat targets. These structural and energy values describe initial relaxation only; no temperature-effect conclusion is supported.
