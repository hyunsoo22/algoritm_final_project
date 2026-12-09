"""Four-neighbor shortest paths. A trace is supplied only outside timed runs."""
from collections import deque
from heapq import heappush, heappop

METHODS = ('BFS', 'Dijkstra', 'A*')


def search(grid, method, trace=None, zero_h=False):
    n = len(grid)
    goal = n*n-1
    bfs = method == 'BFS'
    heuristic = method == 'A*' and not zero_h
    if method not in METHODS:
        raise ValueError(method)
    dist = [-1]*(goal+1)
    parent = [-1]*(goal+1)
    dist[0] = 0
    order = 0
    queue = deque([0]) if bfs else [(2*(n-1) if heuristic else 0, 0, 0, 0)]
    if trace is not None:
        trace.update(expanded=[], peak=1)
    while queue:
        if bfs:
            u = queue.popleft()
        else:
            _, _, u, old = heappop(queue)
            if old != dist[u]:
                continue
        if trace is not None:
            trace['expanded'].append(u)
        if u == goal:
            path = []
            while u != -1:
                path.append(divmod(u, n))
                u = parent[u]
            return dist[goal], path[::-1]
        r,c = divmod(u,n)
        g = dist[u]+1
        for y,x in ((r-1,c),(r,c+1),(r+1,c),(r,c-1)):
            if not (0 <= y < n and 0 <= x < n) or grid[y][x]=='1':
                continue
            v = y*n+x
            if dist[v] != -1 and dist[v] <= g:
                continue
            dist[v],parent[v] = g,u
            if bfs:
                queue.append(v)
            else:
                order += 1
                h = 2*(n-1)-y-x if heuristic else 0
                heappush(queue,(g+h,order,v,g))
            if trace is not None:
                trace['peak'] = max(trace['peak'],len(queue))
    return -1, []


def valid(grid, result):
    d,path = result
    n = len(grid)
    if d == -1:
        return not path
    return (len(path)==d+1 and path[0]==(0,0) and path[-1]==(n-1,n-1)
            and all(0<=r<n and 0<=c<n and grid[r][c]=='0' for r,c in path)
            and all(abs(r-y)+abs(c-x)==1 for (r,c),(y,x) in zip(path,path[1:])))
