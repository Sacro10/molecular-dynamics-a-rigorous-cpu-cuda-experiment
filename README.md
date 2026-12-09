# Molecular dynamics: a rigorous CPU experiment

A reproducible scientific-computing portfolio for a Columbia biomedical engineering undergraduate applying to NVIDIA's Technical Marketing Engineering Intern, Digital Biology and Scientific Computing role.

**Current deliverable:** a measured, reproducible CPU simulation workflow on Apple M4. Six independent stochastic smoke replicas cover 300 K and 330 K, with three seeds per condition. All six pass the broad physical smoke screens; all four local tests pass. This project demonstrates preparation, simulation, analysis, failure detection, and honest performance communication. It does not establish protein function, disease causation, or clinical significance.

CUDA is an optional future extension, outside the current results. No GPU performance or CPU/GPU speedup is claimed. The repository URL retains its original CPU/CUDA name; this README defines the completed CPU scope.

**Question:** At fixed solvent volume in this AMBER14/TIP3P model, how do ubiquitin Cα structural deviation, heavy-atom compactness, and intraprotein hydrogen bonding differ between 300 K and 330 K? The completed smoke configuration uses 0.2 ps equilibration and 0.4 ps production per replica, which cannot answer that question. A separate, unexecuted configuration provides a starting point for longer runs: 1 ns NVT equilibration plus 10 ns production per replica.

[Read the tutorial](docs/TUTORIAL.md) · [Measured results](results/smoke/RESULTS.md) · [Limitations and next runs](docs/LIMITATIONS.md) · [Benchmark protocol](docs/BENCHMARK.md)

## What the CPU runs demonstrate

| Quantity | 300 K target (n=3) | 330 K target (n=3) |
|---|---:|---:|
| Measured mean temperature (K) | 256.8 ± 0.74 | 274.2 ± 4.0 |
| Cα RMSD (nm) | 0.05548 ± 0.0016 | 0.05539 ± 0.0021 |
| Protein heavy-atom Rg (nm) | 1.191 ± 0.0048 | 1.191 ± 0.0046 |
| Protein hydrogen-bond count | 68.57 ± 0.76 | 67.73 ± 0.32 |
| Reporter-free throughput (ns/day) | 4.267 ± 2.0 | 5.549 ± 1.6 |
| Context setup time (s) | 0.3551 ± 0.10 | 0.456 ± 0.19 |

Values are mean ± sample SD across three replica means. Throughput comes from measured 200-step intervals, separately from setup, and is noisy. It is a timing smoke test, not a stable hardware benchmark. The temperatures have not reached their targets: these observations describe initial relaxation, with no supported temperature-effect conclusion. Full energy statistics and raw timings are in the [generated results](results/smoke/RESULTS.md) and CSV files.

A failed minimization was detected, preserved, and excluded; a guarded rerun supplies the replacement replica. This audit trail demonstrates why physical checks matter even when trajectories contain finite coordinates.

![Actual smoke traces](results/smoke/traces.png)

![Measured CPU timings](results/smoke/benchmark.png)

## Reproduce on Linux or macOS

Use Python 3.11. The complete resolved dependency versions from the tested macOS environment are in `requirements-lock.txt`; direct pins are in `requirements.txt`. Linux installation and Docker builds are provided but have not been executed on this Mac. Package wheels and GPU drivers are platform dependent.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-lock.txt
export OPENMM_CPU_THREADS=2 OMP_NUM_THREADS=2
python scripts/inspect_compute.py
# Bundled prepared PDB and system.xml permit exact workload reuse.
# Optional regeneration (changes initial solvent/hydrogen details; archive originals first):
python scripts/prepare.py
# Use a new output directory; existing runs are never overwritten.
python scripts/run.py --config configs/smoke.json --platform CPU --threads 2 --output results/smoke-new
python scripts/analyze.py --input results/smoke-new
pytest -q
```

Tests validate the committed six-run smoke dataset as well as system/topology consistency. To test a newly generated dataset, compare its `checks.json` files and analysis exit status; the automated dataset tests deliberately target `results/smoke`.

Longer CPU runs are optional follow-up work. Estimate runtime from measured throughput before launching the six-replica `configs/production.json` workload; validate equilibration rather than assuming its proposed duration is sufficient. See [limitations and CPU priorities](docs/LIMITATIONS.md).

[Optional CUDA extension](docs/CUDA_EXTENSION.md) retains the commands and comparison protocol for future use. No additional simulation is required to reproduce the committed CPU analysis.

```bash
docker build -t ubiquitin-openmm .
docker run --rm ubiquitin-openmm
# CPU-only container workflow; bind the repository to retain output:
docker run --rm -v "$PWD":/project ubiquitin-openmm python scripts/run.py --output results/docker-smoke
```

The Dockerfile provides a CPU environment; the image has not been built or run locally.

## Repository map

```text
configs/             smoke and planned scientific workloads
scripts/prepare.py   structure filtering, hydrogens, solvent, system serialization
scripts/run.py       minimization, equilibration, production, timing, provenance
scripts/analyze.py   trajectories, replica uncertainty, checks, plots and tables
scripts/inspect_compute.py  hardware/platform inventory
data/raw/            public 1UBQ source PDB
data/prepared/       frozen topology, system XML, provenance hashes
results/smoke/       actual DCDs, states, checkpoints, timings, observables, figures
results/rejected/    preserved failed-minimization replica, excluded from final cohort
results/compute.json host and available-platform inventory
tests/               prepared-system and measured-output checks
docs/                tutorial, methods, performance protocol and limitations
```

Source: [RCSB PDB 1UBQ](https://www.rcsb.org/structure/1UBQ), DOI [10.2210/pdb1UBQ/pdb](https://doi.org/10.2210/pdb1UBQ/pdb), Vijay-Kumar, Bugg and Cook (1987), *Structure of ubiquitin refined at 1.8 Å resolution*. No experimental data were generated in this project. Code: MIT; source structure retains its public PDB provenance.

[Execution record](docs/RUN_LOG.md) documents the discarded preliminary batch, storage workaround, and final validation environment. The [GitHub Actions artifact-validation run](https://github.com/Sacro10/molecular-dynamics-a-rigorous-cpu-cuda-experiment/actions/runs/48095024316) passed on Linux. That workflow reanalyzes committed CPU trajectories and runs tests; it does not execute a fresh simulation or validate Docker/CUDA. The final six-run cohort excludes one rejected minimization attempt, preserved under `results/rejected/`.
