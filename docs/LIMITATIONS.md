# Limitations and optional CPU follow-up

The current deliverable uses the existing CPU smoke dataset. Longer simulations and GPU execution are not required for this CPU portfolio release. No new trajectories were run for this documentation update.

If extending the work, prioritize:

1. **CPU timing stability:** lengthen warmup and timing intervals, repeat measurements under controlled background load, and continue reporting setup separately. The current 200-step measurements establish that timing works, not sustained performance.
2. **CPU equilibration pilot:** choose an affordable duration after estimating wall time from measured runs. Verify temperature distributions, energy behavior and structural integrity before interpreting production frames. Do not assume that the unexecuted `production.json` configuration is affordable or equilibrated.
3. **Scientific sampling:** only after equilibration, extend independent replicas, inspect running means and autocorrelation, and assess block convergence. The proposed 1 ns equilibration plus 10 ns production per replica remains unexecuted and may require further extension.
4. **Sensitivity and interpretation:** test timestep sensitivity if needed; define a separate NPT protocol if ambient-pressure thermal expansion is the intended question. Add a condition-difference interval only when sampling supports it.
5. **Optional CUDA extension:** follow [the separate guide](CUDA_EXTENSION.md) if NVIDIA hardware becomes available. GPU measurements and speedup have not been collected and are outside this release.

Current trajectories contain ten frames each over only 0.4 ps. Their mean temperatures are approximately 257 K (300 K target) and 274 K (330 K target), confirming incomplete thermal equilibration. The broad smoke screens deliberately allow this transient behavior; scientific runs require tighter target-temperature and stationarity checks. They share the same crystal starting basin and solvent arrangement, so stochastic independence does not imply diverse conformational sampling. Their initial relaxation is not an equilibrium ensemble. Neither the current nor a short future run can establish ubiquitin function, unfolding thermodynamics, disease causation or clinical significance. Force-field, water model, protonation, finite box, fixed volume and reference-structure choices all limit interpretation. No experimental validation or absolute free-energy calculation is included.

The current SD quantifies differences between three short replica means, not uncertainty in an equilibrium property. Very small SD may simply indicate shared initialization and inadequate exploration. Whole-system potential energies are dominated by solvent. Automated physical screens are deliberately broad and do not prove stable long-time integration.

Exact seeds do not guarantee bitwise reproducibility across hardware. Serialized states are portable within compatible OpenMM versions; binary checkpoints are generally platform/hardware/version specific. Scripts preserve stage states but do not implement interruption resume. Production runs need disk-space planning and job scheduling. Linux, Docker and CUDA instructions are supplied but not executed here.
