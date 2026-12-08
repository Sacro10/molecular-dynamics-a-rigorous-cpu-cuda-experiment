import importlib.util, json
from pathlib import Path
import numpy as np
import openmm as mm
from openmm import app
ROOT=Path(__file__).resolve().parents[1]

def test_prepared_system_matches_topology():
    pdb=app.PDBFile(str(ROOT/'data/prepared/solvated.pdb'))
    s=mm.XmlSerializer.deserialize((ROOT/'data/prepared/system.xml').read_text())
    assert s.getNumParticles()==pdb.topology.getNumAtoms()
    protein=[r for r in pdb.topology.residues() if r.name not in ['HOH','NA','CL']]
    assert len(protein)==76
    assert s.usesPeriodicBoundaryConditions()

def test_smoke_outputs_are_complete_and_physical():
    runs=list((ROOT/'results/smoke').glob('*K_seed*'))
    assert len(runs)==6
    metadata=[json.loads((run/'metadata.json').read_text()) for run in runs]
    assert {(m['temperature_K'],m['seed']) for m in metadata} == {(t,s) for t in [300,330] for s in [20261,20262,20263]}
    assert len({m['system_sha256'] for m in metadata})==1
    assert len({m['topology_sha256'] for m in metadata})==1
    for run in runs:
        meta=json.loads((run/'metadata.json').read_text())
        assert all(json.loads((run/'checks.json').read_text())['checks'].values())
        assert meta['benchmark_s']>0
        assert np.isclose(meta['ns_per_day'],meta['benchmark_ns']/meta['benchmark_s']*86400)
        obs=np.genfromtxt(run/'observables.csv',delimiter=',',names=True)
        assert len(obs)==10 and np.isclose(obs['time_ps'][-1],0.4)
        assert (run/'final.chk').stat().st_size>0

def test_uncertainty_uses_replica_sample_sd():
    spec=importlib.util.spec_from_file_location('analysis',ROOT/'scripts/analyze.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    mean,sd=mod.summarize([1,2,3])
    assert mean==2 and sd==1

def test_locked_runtime_versions_match():
    import importlib.metadata as metadata
    from packaging.requirements import Requirement
    for line in (ROOT/'requirements-lock.txt').read_text().splitlines():
        req=Requirement(line)
        assert metadata.version(req.name) in req.specifier
    import numpy, matplotlib
    assert numpy.__version__==metadata.version('numpy')
    assert matplotlib.__version__==metadata.version('matplotlib')
