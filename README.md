# Ubiquitin temperature response with OpenMM

A reproducible scientific-computing portfolio for a Columbia biomedical engineering undergraduate applying to NVIDIA's Technical Marketing Engineering Intern, Digital Biology and Scientific Computing role.

**Status:** CPU smoke experiment implemented and measured on Apple M4; CUDA and scientific-length trajectories pending. This project demonstrates preparation, simulation, analysis, and honest performance communication. It does not establish protein function, disease causation, or clinical significance.

**Question:** At fixed solvent volume in this AMBER14/TIP3P model, how do ubiquitin Cα structural deviation, heavy-atom compactness, and intraprotein hydrogen bonding differ between 300 K and 330 K? The planned experiment is three independent stochastic replicas per temperature, 1 ns NVT equilibration plus 10 ns production per replica. The smoke configuration uses 0.2 ps equilibration and 0.4 ps production, which cannot answer that question.

[Read the tutorial](docs/TUTORIAL.md) · [Measured results](results/smoke/RESULTS.md) · [Limitations and next runs](docs/LIMITATIONS.md) · [Benchmark protocol](docs/BENCHMARK.md)

![Actual smoke traces](results/smoke/traces.png)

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

CUDA command on a Linux NVIDIA machine with a compatible driver and CUDA-enabled OpenMM installation:

```bash
python -c 'import openmm as m; print([m.Platform.getPlatform(i).getName() for i in range(m.Platform.getNumPlatforms())])'
nvidia-smi
python scripts/run.py --config configs/smoke.json --platform CPU --threads 2 --output results/linux-cpu-smoke
python scripts/run.py --config configs/smoke.json --platform CUDA --device 0 --output results/linux-cuda-smoke
python scripts/analyze.py --input results/linux-cuda-smoke
# After validating equilibration, physics, and benchmark stability:
python scripts/run.py --config configs/production.json --platform CUDA --device 0 --output results/production-cuda
python scripts/analyze.py --input results/production-cuda
```

For a longer matched CPU baseline, use the same `production.json` with `--platform CPU`, keeping system/topology hashes unchanged. Failure to load CUDA raises an error; no fallback is silently relabeled as CUDA. An OpenCL platform is installed locally but is outside this CPU/CUDA comparison.

```bash
docker build -t ubiquitin-openmm .
docker run --rm ubiquitin-openmm
# CPU-only container workflow; bind the repository to retain output:
docker run --rm -v "$PWD":/project ubiquitin-openmm python scripts/run.py --output results/docker-smoke
```

The Dockerfile is a CPU environment, not a validated CUDA image. For CUDA use the native Linux command above and consult OpenMM's installation documentation for compatible CUDA libraries. Do not assume `--gpus all` alone installs them.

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

[Execution record](docs/RUN_LOG.md) documents the discarded preliminary batch, storage workaround, and final validation environment. The GitHub Actions workflow validates committed artifacts on Linux when pushed; it has not been run here. The final six-run cohort excludes one rejected minimization attempt, preserved under `results/rejected/`.
