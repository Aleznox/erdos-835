from itertools import combinations
def starters(p):
    def rec(V,D,M):
        if not V:
            yield M
            return
        x=min(V)
        for y in sorted(V-{x}):
            d=min(y-x,p+x-y)
            if d not in D:
                yield from rec(V-{x,y},D|{d},M+((x,y),))
    return list(rec(set(range(1,p)),set(),()))
if __name__=='__main__':
    for p in (5,7,11,13,17):
        S=starters(p)
        print(p,len(S),sorted(set(sum(x+y==p for x,y in M) for M in S)))
