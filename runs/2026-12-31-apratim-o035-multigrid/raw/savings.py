import sys; sys.path.insert(0,'src/bench/model')
import counterflow2d as m
A=[('rel',(7.9,4.0)),('abs',(3.4,2.1))]
for t,g in (('assumed',1),('overlap',.25)):
    m.NET['gap']=g
    for nm,(a,b) in A:
        print(t,nm,'saving of mg over rows, both 2 red. [%] (efficiency rows, mg)')
        for nx,ny in m.MESHES:
            print('  ',nx,ny,[(p,round(100*(1-m.step(nx,ny,p,'mg',its=b,reductions=2)['total']/(r:=m.step(nx,ny,p,'rows',its=a,reductions=2)['total'])),1),round(m.ideal(nx,ny)/p/r,2)) for p in (32,64,128,256,512,1024,2048) if nx*ny/p>=16])
m.NET['gap']=1
for nm,k,i,r in (('built rel 3','built',7.9,3),('rows rel 3','rows',7.9,3),('rows abs 3','rows',3.4,3),('rows abs 2','rows',3.4,2),('mg abs 2','mg',2.1,2)):
    print(nm,[(nx,p,round(1e6*m.step(nx,ny,p,k,its=i,reductions=r)['total'])) for nx,ny in m.MESHES[1:3] for p in (256,1024,2048)])
# messages and all-reduces per step
print('per step: messages of the preconditioner (mg: + setup cycle)')
for nx,ny in m.MESHES:
    for p in (32,64,128,256,512,1024,2048):
        if nx*ny/p>=16:
            g=m.grid(nx,ny,p); c=m.multigrid(nx,ny,*g)
            f=lambda k,i:round(i*m.pressure_messages(*g,k)); mb=lambda w,i:round(i*w*8*nx*ny/p/1e3)
            print(f"| {nx}x{ny} | {p} | {f('built',7.9)} / {f('built',3.4)} | {f('rows',7.9)} / {f('rows',3.4)} | {round(5*c['messages'])} / {round(3.1*c['messages'])} | {mb(4,7.9)} / {mb(4,3.4)} | {mb(6,7.9)} / {mb(6,3.4)} | {round(5*c['bytes']/1e3)} / {round(3.1*c['bytes']/1e3)} |")
