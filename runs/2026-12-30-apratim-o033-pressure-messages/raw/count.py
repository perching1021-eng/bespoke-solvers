import subprocess, glob, os, sys
D=os.path.abspath(sys.argv[1])   # folder with the two programs: old (08a2fbcc) and new (98d87707), driver.cpp linked with pressure.cpp and block.cpp of each
def run(exe,nx,ny,px,py,mode,mon):
    out=f"{D}/o/{exe}-{nx}x{ny}-{px}x{py}"; os.makedirs(D+'/o',exist_ok=True)
    subprocess.run(['mpirun','--oversubscribe','-np',str(px*py),'--mca','pml_monitoring_enable','1','--mca','pml_monitoring_enable_output','3','--mca','pml_monitoring_filename',out+'.'+mode,
      f'{D}/{exe}',*map(str,(nx,ny,px,py)),mode,out],check=True,capture_output=True)
    m=[];b=[]
    for r in range(px*py):
        M=B=0
        for l in open(f'{out}.{mode}.{r}.prof'):
            t=l.split('\t')
            if t[0] in 'EI' and len(t)>4 and t[1]!=t[2]: M+=int(t[4].split()[0]); B+=int(t[3].split()[0])
        m.append(M); b.append(B)
    return out,m,b
print('mesh ranks grid its same_bits | msgs/it/rank old model(p-1)*4 expect new expect | bytes/it/rank old new')
for nx,ny in ((100,40),(37,26)):
    for px,py in ((1,1),(2,1),(1,2),(4,1),(2,2),(1,4),(6,1),(3,2),(2,3),(1,6),(8,1),(4,2),(2,4),(1,8)):
        p=px*py; res={}
        for e in ('old','new'):
            o,m1,b1=run(e,nx,ny,px,py,'solve',1); _,m0,b0=run(e,nx,ny,px,py,'other',1)
            its=int(open(o+'.its').read()); res[e]=(its,(sum(m1)-sum(m0))/p/its,(sum(b1)-sum(b0))/p/its,open(o+'.bin','rb').read())
        a,n=res['old'],res['new']
        print(f"{nx}x{ny} {p} {px}x{py} {a[0]}/{n[0]} {a[3]==n[3]} | {a[1]:.2f} {4*(p-1)} {2*(px-1)+2*(p-1)} {n[1]:.2f} {4*(px-1)+2*(py-1)} | {a[2]:.0f} {n[2]:.0f}",flush=True)
