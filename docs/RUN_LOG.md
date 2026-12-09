# Execution record

Local validation date: 2026-12-08. Host: Apple M4, macOS arm64, 16 GiB memory. OpenMM exposed Reference, CPU and OpenCL; CUDA and `nvidia-smi` were absent. No GPU resources were rented and no CUDA result is reported.

A preliminary attempt in the shared parent workspace was invalidated by concurrent environment edits and an out-of-space error during state writing. Its incomplete trajectories were discarded. The deliverable is this independent `ubiquitin-openmm` Git repository with its own virtual environment and a fresh six-replica CPU smoke batch. To fit available storage, stage XML states are gzip-compressed; the raw DCD trajectories and binary final checkpoints remain available. Installed package files were materialized using local hard links to avoid duplicate storage, and the dependency lock includes only this project's dependency closure. Runtime module versions were checked against distribution metadata; stale duplicate NumPy metadata was removed. The first replica had already captured the stale distribution entry; its original entry is retained with an explicit annotation identifying the verified imported module version (2.4.6). Later replicas record 2.4.6 directly.

Preparation was completed before the isolated run, using OpenMM 8.4.0. Its serialized system and topology were copied without changes and identified by SHA-256. Timings describe this local machine under ordinary desktop conditions; no claim of controlled thermal or background-load conditions is made.

Final test counts and measured outcomes are recorded in `results/validation.txt` and `results/smoke/RESULTS.md`. Linux, Docker and CUDA execution remain untested. The smoke duration and short timing window limit all interpretation.

Post-run screening rejected the initial isolated CPU 300 K seed 20261 replica because minimization raised potential energy from approximately −111980 to −111945 kJ/mol. Its trajectory, original metadata and failed checks are preserved in `results/rejected/`, excluded from the final analysis. The driver now retries non-descending minimization up to twice (10× the configured iteration cap for each retry) and aborts before dynamics if energy still fails to decrease. The rejected replica was rerun with the same frozen system, temperature and seeds; the final `results/smoke` cohort contains the replacement and the five passing original replicas. This descent guard is not proof of converged minimization.

## CPU portfolio release

At the user's request, the presentation now centers the existing six-replica CPU dataset. No new simulations or GPU runs were performed for this update. CUDA instructions were retained as an optional extension, the generated results table now contains measured platforms only, and the README reports the actual CPU observables and timing limitations. The earlier Linux GitHub Actions artifact-validation run passed; fresh Linux simulations and Docker/CUDA execution remain untested.
