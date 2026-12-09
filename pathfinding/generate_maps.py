from random import Random


def cases(quick):
    for n in ([16,32] if quick else [32,64,128,256,512]):
        for p in [0,.1,.2,.3]:
            for seed in range(2 if quick else 10):
                rng = Random(seed)
                rows = [''.join('1' if rng.random()<p else '0' for _ in range(n)) for _ in range(n)]
                rows[0]='0'+rows[0][1:]
                rows[-1]=rows[-1][:-1]+'0'
                yield 'random',p,seed,rows
    n = 128
    for kind in ['corridor','detour','blocked']:
        rows = [['0']*n for _ in range(n)]
        if kind=='corridor':
            # A single L-shaped path with an extra pair of turns.
            rows = [['1']*n for _ in range(n)]
            for r in (0,64,n-1):
                rows[r]=['0']*n
            for r in range(1,64):
                rows[r][-1]='0'
            for r in range(65,n-1):
                rows[r][0]='0'
        elif kind=='detour':
            for i,r in enumerate(range(12,n-1,12)):
                rows[r]=['1']*n
                rows[r][0 if i%2 else -1]='0'
        else:
            rows[n//2]=['1']*n
        yield kind,'-',0,[''.join(row) for row in rows]
