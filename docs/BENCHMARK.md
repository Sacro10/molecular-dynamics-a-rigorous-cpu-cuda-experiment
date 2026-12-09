# CPU timing boundaries and optional platform comparison

The current release reports CPU measurements only. CUDA comparison is optional future work; no GPU results or speedup exist.

For a future platform comparison, use the same frozen `system.xml`, solvated PDB, config, temperature, seed, timestep, PME settings and steps on CPU and CUDA. The run metadata stores system and topology hashes. CPU uses two threads by default; CUDA uses mixed precision on device 0. Record actual platform properties, OpenMM/Python/dependency versions, OS, CPU inventory and `nvidia-smi`. Different precision and hardware are explicit experimental factors; do not expect identical trajectories.

Preparation time is recorded once in `data/prepared/provenance.json`. Per-replica `setup_s` covers XML deserialization, integrator/context construction, position upload and first synchronized energy calculation (which may trigger initialization). PDB loading occurs before the loop and is excluded. Minimization, equilibration and production including reporters have independent wall times. Setup must never be added to the steady-state throughput interval.

After production, remove reporters and advance the configured warmup steps. An energy request synchronizes before timing; `perf_counter` brackets `step(benchmark_steps)` and the ending energy request. This includes synchronization/energy-query overhead but no trajectory I/O. That extra interval is not part of the analyzed production trajectory. `final.xml.gz` and `final.chk` are saved before it. Each replica times its own interval.

`ns/day = benchmark_steps × 0.002 ps/step ÷ 1000 ps/ns ÷ measured_seconds × 86400 s/day`.

`production_ns_per_day` is separately recorded and includes reporting overhead. Never derive ns/day from hardware specifications, simulation claims, or planned runtime. The smoke timing is only 200 steps (0.4 ps): useful for testing the measurement code, too short for stable performance characterization. The planned timing is 50,000 steps (100 ps); extend until each timing lasts at least tens of seconds, and use the same updated config on both platforms.

For a credible comparison, run CPU and CUDA sequentially on the same Linux host, with stable power/thermal conditions and no competing workload. Repeat across all three seeds and inspect spread; report the two temperature groups separately. Record GPU driver, CUDA runtime, GPU memory, CPU core allocation and container digest if used. Keep all context setup samples rather than hiding the first one. Compare matched group mean throughputs only after config and hash equality checks; report speedup with variability and raw timings. Cross-machine results must name both hosts and cannot isolate the effect of CUDA alone.

CUDA is **outside the current CPU release**. Local installed platforms are Reference, CPU and OpenCL; no CUDA platform or `nvidia-smi` is available. No GPU benchmark or speedup has been calculated. The supplied CPU Dockerfile and native Linux CUDA instructions have not been validated on Linux hardware.

Once both measured datasets exist, validate workload identity and calculate a speedup table with:

```bash
python scripts/compare_benchmarks.py results/linux-cpu-smoke results/linux-cuda-smoke
```

The ratio of group means and SD of paired seed ratios are descriptive summaries, not a confidence interval. Host differences must still be disclosed.
