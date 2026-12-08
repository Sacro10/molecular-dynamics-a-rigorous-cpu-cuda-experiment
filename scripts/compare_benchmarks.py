"""Compare measured CPU/CUDA groups only when input identities match."""
import argparse,csv,json
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('cpu',type=Path);p.add_argument('cuda',type=Path);p.add_argument('--output',type=Path,default=Path('results/speedup.csv'));a=p.parse_args()
    cpu=[json.loads(x.read_text()) for x in a.cpu.glob('CPU_*K_seed*/metadata.json')]
    cuda=[json.loads(x.read_text()) for x in a.cuda.glob('CUDA_*K_seed*/metadata.json')]
    if not cpu or not cuda: raise SystemExit('Pending: both measured CPU and CUDA runs are required.')
    rows=[]
    for temp in sorted(set(x['temperature_K'] for x in cpu)):
        c={x['seed']:x for x in cpu if x['temperature_K']==temp}
        g={x['seed']:x for x in cuda if x['temperature_K']==temp}
        if set(c)!=set(g):raise ValueError('Replica seed sets differ')
        for seed in c:
            for key in ['config','system_sha256','topology_sha256','atoms']:
                if c[seed][key]!=g[seed][key]:raise ValueError(f'Workload mismatch: {key}')
        cs=np.array([c[s]['ns_per_day'] for s in c]);gs=np.array([g[s]['ns_per_day'] for s in c])
        rows.append(dict(temperature_K=temp,n=len(c),cpu_ns_day_mean=cs.mean(),cuda_ns_day_mean=gs.mean(),
            speedup_ratio_of_means=gs.mean()/cs.mean(),paired_speedup_sd=np.std(gs/cs,ddof=1) if len(c)>1 else float('nan')))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
