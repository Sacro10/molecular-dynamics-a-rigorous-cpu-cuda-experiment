"""Analyze real DCDs; aggregate trajectory means across independent replicas."""
import argparse, csv, json
from pathlib import Path
import numpy as np
import mdtraj as md
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]

def summarize(values):
    x=np.asarray(values,dtype=float)
    return float(x.mean()),float(x.std(ddof=1)) if len(x)>1 else float('nan')

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',default='results/smoke'); args=p.parse_args()
    base=ROOT/args.input
    ref=md.load(str(ROOT/'data/prepared/solvated.pdb'))
    protein=ref.topology.select('protein'); ca=ref.topology.select('protein and name CA')
    heavy=ref.topology.select('protein and element != H')
    rows=[]; all_traces=[]; labels=set()
    for folder in sorted(base.glob('*K_seed*')):
        meta=json.loads((folder/'metadata.json').read_text()); labels.add(meta['config']['label'])
        traj=md.load(str(folder/'trajectory.dcd'),top=ref.topology)
        # OpenMM DCD was written without molecule wrapping. Bond-distance checks below detect breaks.
        rmsd=md.rmsd(traj,ref,atom_indices=ca)
        heavy_traj=traj.atom_slice(heavy)
        rg=md.compute_rg(heavy_traj,masses=np.array([a.element.mass for a in heavy_traj.topology.atoms]))
        prot=traj.atom_slice(protein)
        hb=np.array([len(md.baker_hubbard(prot[i],freq=0,periodic=False,exclude_water=True)) for i in range(len(prot))])
        state=np.genfromtxt(folder/'state.csv',delimiter=',',names=True)
        names=state.dtype.names
        energy=state[names[2]]; temperature=state[names[5]]; density=state[names[7]]
        time_ps=np.arange(1,len(traj)+1)*meta['config']['report_interval_steps']*0.002
        bonds=np.array([(a.index,b.index) for a,b in prot.topology.bonds])
        max_bond=float(md.compute_distances(prot,bonds,periodic=False).max())
        expected=meta['config']['production_steps']//meta['config']['report_interval_steps']
        checks=dict(finite=bool(all(np.isfinite(x).all() for x in [traj.xyz,rmsd,rg,energy,temperature,density])),
            frame_count=len(traj)==expected,minimization_lowered_energy=meta['minimized_potential_kJ_mol']<=meta['initial_potential_kJ_mol'],
            connected_protein=max_bond<0.25,compactness_screen=bool(np.all((rg>0.5)&(rg<2.0))),
            temperature_screen=bool(50<float(np.mean(temperature))<1000),
            density_screen=bool(np.all((density>0.8)&(density<1.3))))
        (folder/'checks.json').write_text(json.dumps(dict(checks=checks,max_protein_bond_nm=max_bond,
            warning='Broad smoke screens, not proof of equilibrated physics.'),indent=2)+'\n')
        with (folder/'observables.csv').open('w') as f:
            w=csv.writer(f); w.writerow(['time_ps','ca_rmsd_nm','heavy_rg_nm','protein_hbonds','potential_kJ_mol','temperature_K','density_g_mL'])
            w.writerows(zip(time_ps,rmsd,rg,hb,energy,temperature,density))
        row=dict(run=folder.name,platform=meta['platform'],temperature_K=meta['temperature_K'],seed=meta['seed'],
            frames=len(traj),production_ps=meta['config']['production_steps']*0.002,
            ca_rmsd_nm=float(rmsd.mean()),heavy_rg_nm=float(rg.mean()),protein_hbonds=float(hb.mean()),
            potential_kJ_mol=float(energy.mean()),temperature_mean_K=float(temperature.mean()),
            setup_s=meta['setup_s'],benchmark_s=meta['benchmark_s'],ns_per_day=meta['ns_per_day'],checks_pass=all(checks.values()))
        rows.append(row); all_traces.append((row,time_ps,rmsd,rg,hb,energy))
    if not rows: raise RuntimeError('No measured runs found')
    with (base/'replicates.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    metrics=['ca_rmsd_nm','heavy_rg_nm','protein_hbonds','potential_kJ_mol','ns_per_day','setup_s','temperature_mean_K']
    grouped=[]
    for plat,temp in sorted(set((r['platform'],r['temperature_K']) for r in rows)):
        subset=[r for r in rows if r['platform']==plat and r['temperature_K']==temp]
        group=dict(platform=plat,temperature_K=temp,n_replicates=len(subset))
        for metric in metrics:
            mean,sd=summarize([r[metric] for r in subset]); group[metric+'_mean']=mean; group[metric+'_sd']=sd
        grouped.append(group)
    with (base/'summary.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(grouped[0])); w.writeheader(); w.writerows(grouped)
    smoke=labels=={'smoke_only'}
    if len(labels)!=1: raise ValueError('Do not mix smoke and scientific runs')
    status='Smoke only' if smoke else 'Production observations; convergence requires review'
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for row,t,*vals in all_traces:
        for ax,val in zip(axes.flat,vals):
            ax.plot(t,val,color='tab:blue' if row['temperature_K']==300 else 'tab:orange',alpha=.6,linestyle={20261:'-',20262:'--',20263:':'}[row['seed']],label=f'{row["temperature_K"]} K, {row["seed"]}')
    for ax,label in zip(axes.flat,['Cα RMSD (nm)','Heavy-atom Rg (nm)','Protein hydrogen bonds','Potential energy (kJ/mol)']):
        ax.set(xlabel='Production time (ps)',ylabel=label)
    axes[0,0].legend(fontsize=6)
    fig.suptitle(status+' — measured trajectories')
    fig.savefig(base/'traces.png',dpi=160); plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(11,3.5),layout='constrained')
    for ax,metric,label in zip(axes,['ca_rmsd_nm','heavy_rg_nm','protein_hbonds'],['Cα RMSD (nm)','Heavy-atom Rg (nm)','Protein hydrogen bonds']):
        for i,g in enumerate(grouped):
            ax.errorbar(i,g[metric+'_mean'],yerr=g[metric+'_sd'],fmt='o',capsize=5)
            vals=[r[metric] for r in rows if r['platform']==g['platform'] and r['temperature_K']==g['temperature_K']]
            ax.scatter(np.full(len(vals),i)+np.linspace(-.08,.08,len(vals)),vals,s=15,color='gray')
        ax.set_xticks(range(len(grouped)),[f'{g["platform"]}\n{g["temperature_K"]} K' for g in grouped]); ax.set_ylabel(label)
    fig.suptitle(status+': trajectory means ± between-replicate SD')
    fig.savefig(base/'replicate_summary.png',dpi=160); plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
    for ax,metric,title in zip(axes,['ns_per_day','setup_s'],['Reporter-free throughput (ns/day)','Context setup (s)']):
        for i,g in enumerate(grouped):
            ax.errorbar(i,g[metric+'_mean'],yerr=g[metric+'_sd'],fmt='o',capsize=4)
        ax.set_xticks(range(len(grouped)),[f'{g["platform"]} {g["temperature_K"]} K' for g in grouped]); ax.set_ylabel(title)
    fig.suptitle(status+' — timing mean ± between-replicate SD')
    fig.savefig(base/'benchmark.png',dpi=160); plt.close(fig)
    lines=['# Measured results','', status+'. Values are mean ± sample SD across replica means; frames are not independent replicates.','', '| Platform | K | n | Cα RMSD (nm) | Heavy Rg (nm) | H bonds | Potential (kJ/mol) | Measured K | ns/day | Setup (s) |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for g in grouped:
        fields=[f'{g[m+"_mean"]:.4g} ± {g[m+"_sd"]:.2g}' for m in ['ca_rmsd_nm','heavy_rg_nm','protein_hbonds','potential_kJ_mol','temperature_mean_K','ns_per_day','setup_s']]
        lines.append(f'| {g["platform"]} | {g["temperature_K"]} | {g["n_replicates"]} | '+ ' | '.join(fields)+' |')
    if not any(r['platform']=='CUDA' for r in rows):
        lines += ['', 'Scope: measured CPU results only. CUDA is an optional future extension; no GPU measurement or speedup is reported.']
    lines += ['',f'Physical screening: {sum(r["checks_pass"] for r in rows)}/{len(rows)} runs passed. See per-run checks.json.','', 'Timing intervals include synchronization. Smoke timings are short and noisy. This table does not calculate CPU/GPU speedup.']
    if smoke: lines += ['', 'Measured temperatures have not equilibrated to the thermostat targets. These structural and energy values describe initial relaxation only; no temperature-effect conclusion is supported.']
    (base/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    assert all(r['checks_pass'] for r in rows), 'Physical screening failed; inspect checks.json'
if __name__=='__main__': main()
