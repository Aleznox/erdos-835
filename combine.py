from audit import *
def prove(paths, fixed=False):
    fam={}
    indexes={}
    for y,path in paths.items():
        rows=json.loads(Path(path).read_text())
        fam[y]=rows
        inv=[0]*680
        for i,row in enumerate(rows):
            check((0,y),[T[k] for k in row])
            if fixed:assert not set(T[k] for k in row).intersection(map(tuple,D['triples']['0,1']))
            for k in row:inv[k]|=1<<i
        indexes[y]=inv
    order=sorted(fam,key=lambda y:len(fam[y]))
    def bits(n):return (1<<n)-1
    A={}
    for i,y in enumerate(order):
        for z in order[i+1:]:
            bad=[]
            for row in fam[y]:
                mask=0
                for k in row:mask|=indexes[z][k]
                bad.append(~mask)
            A[y,z]=bad
    def rec(ys,opt):
        if len(ys)==1:return opt[0].bit_count()
        y=ys[0];m=opt[0];count=0
        while m:
            i=(m&-m).bit_length()-1;m&=m-1
            rest=[]
            for j,z in enumerate(ys[1:],1):
                k=opt[j]&A[y,z][i]
                if not k:break
                rest.append(k)
            else:count+=rec(ys[1:],rest)
        return count
    for i in range(1,len(order)+1):
        a=order[:i]
        n=rec(a,[bits(len(fam[y])) for y in a])
        print(a,n,flush=True)
        if n==0:break
    return n
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    prefix=sys.argv[1]
    assert prefix in ('domain','free')
    Y=list(map(int,sys.argv[2:]))
    assert len(set(Y))==len(Y) and all(1<=y<=14 and (prefix=='free' or y!=1) for y in Y)
    prove({y:Path(f'{prefix}{y}.json') for y in Y},prefix=='domain')
