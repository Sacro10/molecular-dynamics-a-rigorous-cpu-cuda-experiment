"""Write an auditable inventory without inferring GPU availability from OS alone."""
import json, os, platform, subprocess
from pathlib import Path
import openmm as mm

def command(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=20)
        return dict(returncode=p.returncode,stdout=p.stdout,stderr=p.stderr)
    except (FileNotFoundError,subprocess.TimeoutExpired) as e: return {'unavailable':str(e)}

out=dict(host=platform.uname()._asdict(),cpu_count=os.cpu_count(),
    openmm=mm.__version__,platforms=[mm.Platform.getPlatform(i).getName() for i in range(mm.Platform.getNumPlatforms())],
    nvidia_smi=command(['nvidia-smi']),linux_cpu=command(['lscpu']),
    mac_cpu_memory=command(['sysctl','machdep.cpu.brand_string','hw.memsize']),
    cuda_status='pending until a CUDA Context and measured workload succeed')
Path('results').mkdir(exist_ok=True)
Path('results/compute.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
