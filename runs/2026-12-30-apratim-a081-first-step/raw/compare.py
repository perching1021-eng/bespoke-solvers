"""Change old -> new (and old -> nudge: the old rule with 1.1e-6 s, a measure of how much the start alone matters): rms over the old field's range; heat, peak T relative."""
import os,re,math,sys
F='REPO/results/a081/full/'
def field(p):
    t=open(p).read(); i=t.find('internalField'); body=t[t.index('(',i)+1:]
    if 'vector' in t[i:i+80]: v=[tuple(map(float,m)) for m in re.findall(r'\((\S+) (\S+) \S+\)',body)]; return {'Ux':[a for a,_ in v],'Uy':[b for _,b in v]}
    return {os.path.basename(p):[float(x) for x in body[:body.index(')')].split()]}
def rel(a,b):
    r=max(a)-min(a); return math.sqrt(sum((x-y)**2 for x,y in zip(a,b))/len(a))/r if r>0 else 0
def at(log,t):
    for l in open(log):
        m=re.match(r'\d+ t (\S+) .*?Tmax (\S+) heat (\S+)',l)
        if m and abs(float(m[1])-t)<1e-9: return float(m[2]),float(m[3])
for case in sorted(os.listdir(F)):
    for who in ('new','nudge'):
        d=F+case+'/'
        if not os.path.exists(d+who+'/log') or 'END steps' not in open(d+who+'/log').read(): continue
        S=[int(re.search(r'END steps (\d+)',open(d+w+'/log').read())[1]) for w in ('old',who)]
        E=[re.search(r'largest mass error (\S+)',open(d+w+'/log').read())[1] for w in ('old',who)]
        print(f"{case} old->{who}: steps {S[0]} -> {S[1]} ({100*(S[1]/S[0]-1):+.2f} %), largest mass error {E[0]} -> {E[1]}")
        for t in sorted((x for x in os.listdir(d+'old/out') if re.match(r'[\d.]+$',x)),key=float):
            c={}
            for f in ('T','U','CH4','O2','CO2','H2O','CO','OH'):
                p=f'{d}old/out/{t}/{f}'
                if os.path.exists(p):
                    a,b=field(p),field(f'{d}{who}/out/{t}/{f}')
                    for k in a: c[k]=rel(a[k],b[k])
            a,b=at(d+'old/log',float(t)),at(d+who+'/log',float(t)); c['peakT']=abs(b[0]/a[0]-1); c['heat']=abs(b[1]/a[1]-1) if a[1] else 0
            q=max(c,key=c.get); print(f"   {t:>5s} s: T {c['T']:.1e}  largest {c[q]:.1e} ({q})  heat {c['heat']:.1e} peakT {c['peakT']:.1e}")
