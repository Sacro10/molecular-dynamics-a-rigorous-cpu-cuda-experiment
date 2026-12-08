"""Run independent NVT replicas, then a synchronized reporter-free throughput interval."""
import argparse, gzip, hashlib, importlib.metadata, json, os, platform, subprocess, time
from pathlib import Path
import openmm as mm
from openmm import app, unit
ROOT = Path(__file__).resolve().parents[1]

def sync(sim):
    return sim.context.getState(getEnergy=True)  # forces CUDA completion

def save_state(sim, path):
    state=sim.context.getState(getPositions=True,getVelocities=True,getParameters=True,getIntegratorParameters=True)
    with gzip.open(path,"wt") as f: f.write(mm.XmlSerializer.serialize(state))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--config', default='configs/smoke.json')
    p.add_argument('--platform', choices=['CPU','CUDA'], default='CPU')
    p.add_argument('--threads', type=int, default=2)
    p.add_argument('--device', default='0')
    p.add_argument('--temperature',type=int,help='Run only one configured temperature')
    p.add_argument('--seed',type=int,help='Run only one configured seed')
    p.add_argument('--output', default='results/smoke')
    args=p.parse_args(); cfg=json.loads((ROOT/args.config).read_text())
    plat=mm.Platform.getPlatformByName(args.platform) # fail explicitly if absent
    props={'Threads':str(args.threads)} if args.platform=='CPU' else {'Precision':'mixed','DeviceIndex':args.device}
    system_path=ROOT/'data/prepared/system.xml'
    pdb=app.PDBFile(str(ROOT/'data/prepared/solvated.pdb'))
    for temp in cfg['temperatures_K']:
        if args.temperature is not None and temp!=args.temperature: continue
        for seed in cfg['seeds']:
            if args.seed is not None and seed!=args.seed: continue
            out=ROOT/args.output/f'{args.platform}_{temp}K_seed{seed}'
            out.mkdir(parents=True,exist_ok=False)
            t=time.perf_counter()
            system=mm.XmlSerializer.deserialize(system_path.read_text())
            integrator=mm.LangevinMiddleIntegrator(temp*unit.kelvin,1/unit.picosecond,0.002*unit.picoseconds)
            integrator.setRandomNumberSeed(seed)
            sim=app.Simulation(pdb.topology,system,integrator,plat,props)
            sim.context.setPositions(pdb.positions); sync(sim)
            setup=time.perf_counter()-t
            e0=sync(sim).getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole)
            t=time.perf_counter()
            sim.minimizeEnergy(tolerance=10*unit.kilojoule_per_mole/unit.nanometer,maxIterations=cfg['minimize_iterations'])
            e1=sync(sim).getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole)
            attempts=1
            while e1>=e0 and attempts<3:
                sim.minimizeEnergy(tolerance=10*unit.kilojoule_per_mole/unit.nanometer,maxIterations=cfg['minimize_iterations']*10)
                e1=sync(sim).getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole)
                attempts+=1
            if not e1<e0: raise RuntimeError('Minimization failed to lower energy; dynamics aborted')
            minimize_s=time.perf_counter()-t
            save_state(sim,out/"minimized.xml.gz")
            sim.context.setVelocitiesToTemperature(temp*unit.kelvin,seed+100000)
            t=time.perf_counter(); sim.step(cfg['equilibration_steps']); sync(sim)
            equil_s=time.perf_counter()-t
            save_state(sim,out/"equilibrated.xml.gz")
            sim.currentStep=0; sim.context.setTime(0*unit.picosecond)
            interval=cfg['report_interval_steps']
            sim.reporters.append(app.DCDReporter(str(out/'trajectory.dcd'),interval,enforcePeriodicBox=False))
            sim.reporters.append(app.StateDataReporter(str(out/'state.csv'),interval,step=True,time=True,
                potentialEnergy=True,kineticEnergy=True,totalEnergy=True,temperature=True,volume=True,density=True))
            t=time.perf_counter(); sim.step(cfg['production_steps']); sync(sim)
            production_s=time.perf_counter()-t
            save_state(sim,out/"final.xml.gz"); sim.saveCheckpoint(str(out/'final.chk'))
            sim.reporters.clear()
            sim.step(cfg['benchmark_warmup_steps']); sync(sim)
            t=time.perf_counter(); sim.step(cfg['benchmark_steps']); sync(sim)
            elapsed=time.perf_counter()-t
            actual_props={k:plat.getPropertyValue(sim.context,k) for k in plat.getPropertyNames()}
            try: gpu=subprocess.check_output(['nvidia-smi'],text=True)
            except FileNotFoundError: gpu='unavailable'
            meta=dict(config=cfg,platform=args.platform,platform_properties=actual_props,
                temperature_K=temp,seed=seed,velocity_seed=seed+100000,setup_s=setup,
                minimization_s=minimize_s,minimization_attempts=attempts,equilibration_s=equil_s,production_s=production_s,
                initial_potential_kJ_mol=e0,minimized_potential_kJ_mol=e1,
                benchmark_s=elapsed,benchmark_steps=cfg['benchmark_steps'],
                benchmark_ns=cfg['benchmark_steps']*0.002/1000,
                ns_per_day=cfg['benchmark_steps']*0.002/1000/elapsed*86400,
                production_ns_per_day=cfg['production_steps']*0.002/1000/production_s*86400,
                host=platform.uname()._asdict(),python=platform.python_version(),
                versions={n:importlib.metadata.version(n) for n in ['openmm','numpy','mdtraj','matplotlib']},
                gpu_inventory=gpu,atoms=system.getNumParticles(),
                system_sha256=hashlib.sha256(system_path.read_bytes()).hexdigest(),
                topology_sha256=hashlib.sha256((ROOT/'data/prepared/solvated.pdb').read_bytes()).hexdigest())
            (out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
            print(f'{out.name}: {meta["ns_per_day"]:.2f} ns/day',flush=True)
            del sim, integrator, system
if __name__=='__main__': main()
