# Optional CUDA extension

The current portfolio release uses measured CPU results only. No GPU run or CPU/GPU speedup has been measured. This guide preserves an optional future extension; it is not a requirement to reproduce the existing results.

On a Linux NVIDIA machine, install compatible drivers and a CUDA-enabled OpenMM environment. Inspect compute first, verify CUDA context creation, and reuse the committed system and topology without regenerating them. Commands below have not been executed on NVIDIA hardware.

```bash
python scripts/inspect_compute.py
nvidia-smi
python scripts/run.py --config configs/smoke.json --platform CPU --threads 2 --output results/linux-cpu-smoke
python scripts/run.py --config configs/smoke.json --platform CUDA --device 0 --output results/linux-cuda-smoke
python scripts/analyze.py --input results/linux-cpu-smoke
python scripts/analyze.py --input results/linux-cuda-smoke
python scripts/compare_benchmarks.py results/linux-cpu-smoke results/linux-cuda-smoke
```

Follow [the benchmark protocol](BENCHMARK.md). Match configurations, seeds and system/topology hashes. Use the same host for a controlled platform comparison. Keep setup separate from throughput, retain warmup and synchronization, and lengthen timing intervals before claiming stable performance. CPU and CUDA precision differ; identical trajectories are not expected. A CUDA failure must not be silently relabeled as a successful GPU run.

Only after smoke validation and a measured runtime estimate should longer CUDA runs be considered:

```bash
python scripts/run.py --config configs/production.json --platform CUDA --device 0 --output results/production-cuda
python scripts/analyze.py --input results/production-cuda
```

The proposed duration does not guarantee equilibration or adequate sampling. The existing Dockerfile is a CPU environment and has not been validated as a CUDA image.
