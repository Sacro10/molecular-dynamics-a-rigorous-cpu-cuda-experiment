# From structure to a defensible comparison

## 1. Ask a question the model can address

Ubiquitin is small enough for an accessible explicit-solvent demonstration, and 1UBQ supplies a complete 76-residue chain. We ask about structural observables over a specified time window at two temperatures. A hypothesis to test is that 330 K increases structural fluctuations relative to 300 K. Neither unfolding nor a directional effect is assumed. A null or inconsistent difference is a valid result.

The estimand is the difference between average replica-level production means (330 minus 300 K), conditional on this force field, fixed volume, protonation assignment and shared crystal-derived starting basin. The current smoke output does not estimate an equilibrium temperature effect. Plan three 10 ns production replicas per condition after 1 ns equilibration, inspect stationarity, then extend if needed. Three replicas provide only a coarse estimate of variability.

## 2. Prepare a transparent model

`prepare.py` retains chain A, removes crystallographic waters, validates residues 1–76 and uses OpenMM template matching to reject missing heavy atoms. It adds hydrogens at nominal pH 7 using OpenMM residue rules (not a pKa calculation), then adds TIP3P water with 1.0 nm padding, 0.15 M NaCl and charge neutralization. No mutation, ligand parameterization, or missing-residue modeling is required. Protonation and terminal charges are model assumptions; inspect the prepared PDB before extending this work.

AMBER parameters are loaded from `amber14-all.xml` and `amber14/tip3p.xml`, including compatible ions. PME electrostatics, 1.0 nm real-space cutoff, OpenMM default PME error tolerance and switching/dispersion settings are serialized in `system.xml`. Hydrogens are constrained, water is rigid, and the timestep is 2 fs. The thermostat is LangevinMiddle with 1 ps⁻¹ friction. Temperature is in kelvin, distance in nm, time in ps and potential energy in kJ/mol.

Python preparation seed 1701 controls random choices available through Python, but preparation is not promised bitwise reproducible across platforms or OpenMM releases. The committed solvated PDB and serialized system, with SHA-256 hashes, are the frozen workload. Do not regenerate them separately on CPU and CUDA for a benchmark.

## 3. Minimize, equilibrate, sample

Each run creates a fresh context, minimizes the same structure, assigns independent velocities and thermostat randomness, equilibrates at its target temperature, and writes only production frames to DCD. Seeds 20261, 20262 and 20263 identify the replicas; velocity seeds are seed + 100000. Seeds are reused across temperatures as matched labels, not independent crystal structures. Numerical execution is not guaranteed deterministic, especially across devices.

Production is NVT with the same fixed box at both temperatures. This deliberately isolates temperature under a fixed-volume constraint; it does not represent ambient-pressure thermal expansion. There is no barostat. Do not interpret temperature-dependent pressure, density or absolute system energy as a biological effect. To study constant-pressure behavior later, design a separate NPT protocol with density equilibration, its own recorded barostat seeds and a fresh benchmark definition.

Minimization has a 10 kJ mol⁻¹ nm⁻¹ force tolerance and an iteration cap, so convergence is not guaranteed by the cap alone. If energy does not decrease, the driver retries up to twice with ten times the iteration cap and records the attempt count; persistent failure aborts before dynamics. Compare initial and minimized energies, inspect structures and extend minimization before scientific runs if necessary. The smoke minimizes for at most 100 iterations; the planned run uses 1000.

## 4. Analyze observables and uncertainty

* Cα RMSD: least-squares fitted to the prepared crystal-derived Cα coordinates, removes rotation and translation. It measures deviation from a reference, not activity.
* Radius of gyration: mass-weighted protein heavy atoms; compactness rather than detailed folding topology.
* Hydrogen bonds: protein-only MDTraj Baker–Hubbard geometric counts, NH/OH donors and N/O acceptors, H–acceptor distance <0.25 nm and donor–H–acceptor angle >120°. Count donor–hydrogen–acceptor triplets per frame. Equivalent hydrogens can contribute distinct triplets. This is an operational geometry measure, not bond energy; solvent bridges are excluded.
* Potential energy: whole solvated system, useful for stability inspection. The extensive solvent contribution prevents interpreting a temperature difference as protein stability or free energy.

DCD frames are written without periodic wrapping, keeping the initially whole protein intact. A maximum protein bond-length screen catches broken coordinate imaging; image/reconstruct molecules first if importing other trajectories. RMSD fitting is separate from heavy-atom Rg and hydrogen-bond calculations.

The pipeline writes one mean per trajectory, then mean ± sample SD across replicas. SD reports replica spread, not a confidence interval or independent-frame error. Frames within a trajectory are correlated. For longer runs, inspect running means, time blocks and autocorrelation; estimate effective sample size and use replica-level resampling for the condition difference only after verifying sufficient sampling. Do not bootstrap individual frames as independent observations.

Finite values, frame counts, energy reduction, protein connectivity (<0.25 nm bonds), heavy-atom Rg (0.5–2.0 nm), density (0.8–1.3 g/mL), and a broad mean-temperature range (50–1000 K) are automated smoke screens. These permissive thresholds catch gross failures; they cannot establish equilibration or integration accuracy. The DCD/CSV outputs permit tighter scientific validation, timestep sensitivity and structural inspection.

## 5. Explain the CPU result and optional GPU extension

This release demonstrates the CPU workflow and its validation limits. GPU acceleration is a future extension, not a measured result.

At each MD step, OpenMM evaluates many forces and advances coupled coordinates. Nonbonded pair calculations and PME work offer parallel computation that CUDA can execute on NVIDIA GPUs. Faster sampling can make independent replicas and longer windows practical. Speed alone does not fix force-field bias or insufficient sampling.

Context initialization, kernel compilation and data transfer can dominate short jobs. This is why setup and steady-state timing are separated, warmup is outside the timed interval and a GPU synchronization brackets measurement. The existing tiny CPU interval is a measured smoke benchmark, not a GPU purchasing recommendation. A measured speedup requires the identical workload on both platforms; none is available yet.

A useful technical marketing demonstration should show a traceable plot, explain what the workload represents, disclose timing boundaries and uncertainty, and connect acceleration to the scientific work it enables without implying results not measured.

## Primary references

* [RCSB 1UBQ](https://www.rcsb.org/structure/1UBQ)
* [OpenMM simulation guide](https://docs.openmm.org/8.4.0/userguide/application/02_running_sims.html)
* [OpenMM platform properties](https://docs.openmm.org/8.4.0/userguide/library/04_platform_specifics.html)
* [OpenMM installation](https://docs.openmm.org/8.4.0/userguide/application/01_getting_started.html)
* [MDTraj Baker–Hubbard definition](https://mdtraj.readthedocs.io/en/stable/api/generated/mdtraj.baker_hubbard.html)
