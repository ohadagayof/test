import math
def cubics(pts):
    """closed smooth curve through pts [(x,y,corner)] -> [(p0,c1,c2,p3)]"""
    n=len(pts);T=[]
    for i,(x,y,c) in enumerate(pts):
        a=pts[i-1];b=pts[(i+1)%n]
        d1=math.hypot(x-a[0],y-a[1]) or 1;d2=math.hypot(b[0]-x,b[1]-y) or 1
        # tangent weighted to the nearer neighbour (non-uniform Catmull-Rom)
        tx=(x-a[0])/d1*d2+(b[0]-x)/d2*d1;ty=(y-a[1])/d1*d2+(b[1]-y)/d2*d1
        l=math.hypot(tx,ty) or 1;T.append((tx/l,ty/l))
    out=[]
    for i in range(n):
        p,q=pts[i],pts[(i+1)%n];d=math.hypot(q[0]-p[0],q[1]-p[1])/3
        c1=(p[0]+T[i][0]*d,p[1]+T[i][1]*d) if not p[2] else (p[0]+(q[0]-p[0])/3,p[1]+(q[1]-p[1])/3)
        t=T[(i+1)%n];c2=(q[0]-t[0]*d,q[1]-t[1]*d) if not q[2] else (q[0]-(q[0]-p[0])/3,q[1]-(q[1]-p[1])/3)
        out.append((p[:2],c1,c2,q[:2]))
    return out
def flat(cs,k=10):
    o=[]
    for a,b,c,d in cs:
        for i in range(k):
            t=i/k;u=1-t
            o.append(tuple(u**3*a[j]+3*u*u*t*b[j]+3*u*t*t*c[j]+t**3*d[j] for j in(0,1)))
    return o
