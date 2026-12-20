from domains import *
def full(y):
    d=enumerate_pair((0,y),{})
    path=Path(f'free{y}.json')
    path.write_text(json.dumps(d))
    if y==1:
        assert sorted(T.index(tuple(t)) for t in D['triples']['0,1']) in d
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(full,map(int,sys.argv[1:])))
