"""start.py T_END LABEL=ENV... : mass error of the start, one reaction, four meshes. ENV like F0.01 (fraction of the explicit limit), D1e-6 (seconds), optional /G1.1"""
import subprocess,os,re,sys
R='REPO'; C=R+'/cases/counterflow2d/openfoam/spec/counterFlowFlame2D/constant'
def go(nx,ny,cfg,t,extra=()):
    e=dict(os.environ)
    extra=list(extra)
    for c in cfg.split('/'):
        if c[0]=='C': extra.append('change='+c[1:])
        elif c[0]=='M': extra.append('mass_time='+c[1:])
        elif c[0]=='P': extra.append('pressure_tol='+c[1:])
        else: e[{'F':'A081_F','D':'A081_DT','G':'A081_G'}[c[0]]]=c[1:]
    o=subprocess.run(['mpirun','--oversubscribe','-np','8',R+'/results/a081/exp/b/counterflow2d',R+'/results/a081/src/solvers/counterflow2d/config/one-reaction.ini','reactions='+C+'/reactions','thermo='+C+'/thermo.compressibleGas',f'nx={nx}',f'ny={ny}',f'snapshots={t}','out=none','report_every=1',*extra],env=e,capture_output=True,text=True,stdin=subprocess.DEVNULL)
    if 'END steps' not in o.stdout: print('FAILED',nx,cfg,(o.stdout+o.stderr)[-300:]); return None
    S=[(float(m[1]),float(m[2]),float(m[3])) for m in re.finditer(r' t (\S+) dt (\S+) .*?mass-err (\S+)',o.stdout)]
    return re.search(r'FIRST.*',o.stdout)[0],S,re.search(r'largest mass error (\S+) at (\S+)',o.stdout)
if __name__=='__main__':
    t=sys.argv[1]; print('rule       mesh      first dt  fraction | error after step 1 | largest to',t,'s, at | steps')
    for cfg in sys.argv[2:]:
        for nx in (100,200,800,1600):
            r=go(nx,nx*2//5,cfg,t)
            if r: f=r[0].split(); print(f"{cfg:10s} {nx}x{nx*2//5:<4d} {f[2].strip(',')} {f[-1]:>8s} | {r[1][0][2]:+.2e} | {r[2][1]} {r[2][2]} | {len(r[1])}",flush=True)
