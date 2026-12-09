"""Run from the project directory. Each completed map gets a checkpoint."""
import argparse, csv, json, platform, random, sys
from pathlib import Path
from statistics import median, quantiles
from time import perf_counter_ns
from collections import defaultdict
from algorithms import METHODS, search, valid
from generate_maps import cases


def save(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def measure(grid,idx,quick):
    rng=random.Random(2026+idx)
    methods=list(METHODS)
    times={m:[] for m in methods}
    for trial in range(-1 if quick else -3,2 if quick else 20):
        rng.shuffle(methods)
        for m in methods:
            start=perf_counter_ns()
            result=search(grid,m)
            elapsed=perf_counter_ns()-start
            if trial>=0:
                times[m].append(elapsed)
            del result
    rows=[]
    for m in METHODS:
        trace={}
        d,path=search(grid,m,trace)
        if not valid(grid,(d,path)):
            raise ValueError((idx,m,'invalid path'))
        rows.append(dict(method=m,distance=d,reachable=d>=0,expanded=len(trace['expanded']),
                         peak=trace['peak'],ms=median(times[m])/1e6,samples_ns=times[m]))
    if len({r['distance'] for r in rows})!=1:
        raise ValueError((idx,'distance mismatch'))
    for row in rows:
        row['bfs_over_method']=rows[0]['ms']/row['ms']
    return rows


def summarize(out,rows):
    groups=defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in ('kind','n','p','reachable','method'))].append(row)
    summary=[]
    for (kind,n,p,ok,m),group in groups.items():
        total=sum(len(v) for k,v in groups.items() if k[:3]==(kind,n,p) and k[-1]==m)
        good=sum(len(v) for k,v in groups.items() if k[:3]==(kind,n,p) and k[-1]==m and k[3])
        item=dict(kind=kind,n=n,p=p,reachable=ok,method=m,count=len(group),success_rate=good/total)
        for key in ('ms','expanded','peak','bfs_over_method'):
            vals=[r[key] for r in group]
            a,b,c=quantiles(vals,method='inclusive') if len(vals)>1 else vals*3
            item.update({key+'_q1':a,key:b,key+'_q3':c,key+'_iqr':c-a})
        summary.append(item)
    save(out/'summary.csv',summary)
    return summary


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true')
    quick=parser.parse_args().quick
    out=Path('demo' if quick else 'results')
    for folder in ['maps','runs','figures']:
        (out/folder).mkdir(parents=True,exist_ok=True)
    cpu=platform.processor()
    if Path('/proc/cpuinfo').exists():
        cpu=next((s.split(':',1)[1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines() if s.startswith('model name')),cpu)
    env=dict(OS=platform.platform(),CPU=cpu,Python=sys.version,quick=quick)
    meta=out/'environment.json'
    if meta.exists() and json.loads(meta.read_text())!=env:
        raise RuntimeError('Environment changed. Rename the old output directory before restarting.')
    meta.write_text(json.dumps(env,indent=2))
    print(env,flush=True)
    rows=[]
    total=19 if quick else 203
    for i,(kind,p,seed,grid) in enumerate(cases(quick),1):
        name=f'{i:03d}_{kind}_{len(grid)}_{p}_{seed}'
        file=out/'maps'/(name+'.txt')
        data='\n'.join(grid)+'\n'
        if file.exists() and file.read_text()!=data:
            raise ValueError('Map changed: '+name)
        file.write_text(data)
        checkpoint=out/'runs'/(name+'.json')
        if not checkpoint.exists():
            metrics=measure(grid,i,quick)
            tmp=checkpoint.with_suffix('.tmp')
            tmp.write_text(json.dumps(metrics,indent=2))
            tmp.replace(checkpoint)
        metrics=json.loads(checkpoint.read_text())
        for r in metrics:
            rows.append(dict(map_id=name,kind=kind,n=len(grid),p=p,seed=seed,
                             actual_blocked=sum(s.count('1') for s in grid)/len(grid)**2,**r))
        print(f'[{i}/{total}] {name} distance={metrics[0]["distance"]}',flush=True)
    save(out/'measurements.csv',rows)
    summary=summarize(out,rows)
    from visualize import draw
    draw(out,rows,summary)
    print('DEMO' if quick else 'FULL',f'| agreement {total}/{total} | output: {out}')
    for r in rows[-9:]:
        print('%-10s %-9s distance=%4d expanded=%5d peak=%4d median=%8.3f ms' %
              tuple(r[k] for k in ('kind','method','distance','expanded','peak','ms')))


if __name__=='__main__':
    main()
