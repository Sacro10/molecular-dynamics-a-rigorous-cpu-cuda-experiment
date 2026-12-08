"""Validate complete chain A, rebuild hydrogens and solvent, serialize one shared system."""
import hashlib, json, random, time
from pathlib import Path
import openmm as mm
from openmm import app, unit

ROOT = Path(__file__).resolve().parents[1]

def main():
    start = time.perf_counter()
    raw = ROOT/'data/raw/1UBQ.pdb'
    pdb = app.PDBFile(str(raw))
    model = app.Modeller(pdb.topology, pdb.positions)
    model.delete([r for r in model.topology.residues() if r.chain.id != 'A' or r.name == 'HOH'])
    residues = list(model.topology.residues())
    assert len(residues) == 76 and [int(r.id) for r in residues] == list(range(1,77))
    # Missing heavy atoms are rejected by template matching, never silently invented.
    ff = app.ForceField('amber14-all.xml', 'amber14/tip3p.xml')
    random.seed(1701)
    model.addHydrogens(ff, pH=7.0, platform=mm.Platform.getPlatformByName('CPU'))
    model.addSolvent(ff, model='tip3p', padding=1.0*unit.nanometer,
                     ionicStrength=0.15*unit.molar, neutralize=True)
    system = ff.createSystem(model.topology, nonbondedMethod=app.PME,
                             nonbondedCutoff=1.0*unit.nanometer,
                             constraints=app.HBonds, rigidWater=True)
    out = ROOT/'data/prepared'; out.mkdir(parents=True, exist_ok=True)
    with (out/'solvated.pdb').open('w') as f:
        app.PDBFile.writeFile(model.topology, model.positions, f)
    (out/'system.xml').write_text(mm.XmlSerializer.serialize(system))
    meta = dict(source='https://files.rcsb.org/download/1UBQ.pdb',
        source_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),
        preparation_seed=1701, pH=7.0, forcefield=['amber14-all.xml','amber14/tip3p.xml'],
        atoms=system.getNumParticles(), residues=len(list(model.topology.residues())),
        preparation_s=time.perf_counter()-start, openmm=mm.__version__)
    meta['system_sha256'] = hashlib.sha256((out/'system.xml').read_bytes()).hexdigest()
    (out/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps(meta,indent=2))

if __name__ == '__main__': main()
