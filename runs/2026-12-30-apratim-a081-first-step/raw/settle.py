"""Does the result settle as the first step shrinks? Every rule against F0.03125 (smallest first step), same snapshot list."""
src=open('snap.py').read().split('L=[]')[0]; exec(src)
for n in (100,200,400):
    for t in ('0.005','0.02','0.05','0.1'):
        for c in ('D1e-6','F0.125'): print(n,t,f'{c:7s}',cmp(f'mesh/{n}/F0.03125',f'mesh/{n}/{c}',t))
