from audit import *
import concurrent.futures as cf
def enumerate_pair(p,L):
    avoid={t for q in L if set(q)&set(p) for t in L[q]}
    R=[t for t in T if t not in avoid and allowed(p,t)]
    idx={e:i for i,e in enumerate(sorted(set(O.values()))+sorted(set(E)-M[p[0]]-M[p[1]]))}
    lines=[' '.join(str(idx[e]) for e in edges[t]+[O[t]]) for t in R]
    inp=str(len(R))+'\n'+'\n'.join(lines)+'\n'
    s=subprocess.run(['./fast.exe'],input=inp,text=True,capture_output=True,check=True)
    nodes,n=map(int,s.stderr.split())
    matches=[]
    for line in s.stdout.splitlines():
        tris=[R[int(j)] for j in line.split()]
        check(p,tris)
        assert not avoid.intersection(tris)
        matches.append(sorted(T.index(t) for t in tris))
    assert n==len(matches)==len(set(map(tuple,matches)))
    print(p,len(R),nodes,n,flush=True)
    return matches
