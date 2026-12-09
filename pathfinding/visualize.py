import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from algorithms import METHODS,search


def draw(out,rows,summary):
    dest=out/'figures'
    for key,label in [('ms','Median runtime (ms)'),('expanded','Expanded cells'),('peak','Peak queue size')]:
        for ok in [True,False]:
            fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
            for p,ax in zip([0,.1,.2,.3],axes.flat):
                for m,marker in zip(METHODS,'os^'):
                    group=[r for r in summary if r['kind']=='random' and r['p']==p and r['reachable']==ok and r['method']==m]
                    x=[r['n'] for r in group]
                    ax.plot(x,[r[key] for r in group],marker=marker,label=m)
                    ax.fill_between(x,[r[key+'_q1'] for r in group],[r[key+'_q3'] for r in group],alpha=.12)
                if not ax.has_data() or not any(len(line.get_xdata()) for line in ax.lines):
                    ax.text(.5,.5,'No maps',ha='center',transform=ax.transAxes)
                else:
                    ax.set_xscale('log',base=2)
                    ax.set_yscale('log')
                    ax.set_xticks(x,labels=x)
                ax.set(title=f'p = {p}',xlabel='Grid side N',ylabel=label)
                ax.grid(alpha=.2)
            axes[0,0].legend()
            state='reachable' if ok else 'unreachable'
            fig.suptitle(f'{state.capitalize()} maps   /   median and middle 50%')
            fig.savefig(dest/f'{key}_{state}.png',dpi=160)
            plt.close(fig)
    sample=next((r for r in rows if r['p']==.2 and r['reachable']),rows[0])
    for row in [sample,*rows[-9::3]]:
        grid=(out/'maps'/(row['map_id']+'.txt')).read_text().splitlines()
        n=len(grid)
        fig,axes=plt.subplots(1,3,figsize=(12,4.6),layout='constrained')
        for ax,m in zip(axes,METHODS):
            trace={}
            d,path=search(grid,m,trace)
            pixels=[[int(x) for x in s] for s in grid]
            for u in trace['expanded']:
                pixels[u//n][u%n]=2
            for y,x in path:
                pixels[y][x]=3
            ax.imshow(pixels,cmap=ListedColormap(['white','#283344','#93c8ed','#ed8100']),vmin=0,vmax=3,interpolation='nearest')
            ax.scatter([0,n-1],[0,n-1],c=['green','red'],s=30,clip_on=False)
            ax.set_title(f"{m}    expanded {len(trace['expanded'])}    d={d}")
            ax.set_axis_off()
        fig.suptitle(row['map_id']+'    |    blue: expanded    orange: path    dark: wall    green: start    red: goal')
        fig.savefig(dest/(row['kind']+'.png'),dpi=180)
        plt.close(fig)
