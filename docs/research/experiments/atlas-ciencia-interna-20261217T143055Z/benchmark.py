"""MFC 0.4 synthetic scale benchmark. No empirical data."""
import json, numpy as np
SEED=20261217
def boxcount(points, levels):
    return [int(len(np.unique(np.floor(points*(2**k)).astype('int64'),axis=0))) for k in levels]
def slope(count,levels):
    return float(np.polyfit(np.array(levels)*np.log(2),np.log(count),1)[0])
def fractal(rng):
    depth=7; xy=np.zeros((1,2)); shifts=np.array([[0,0],[1,0],[0,1]])
    for k in range(depth): xy=(xy[:,None,:]*2+shifts[None,:,:]).reshape(-1,2)
    p=(xy+.5)/2**depth
    grid=np.arange(2**(2*depth)); idx=rng.choice(grid,len(p),replace=False)
    q=np.column_stack([idx//2**depth,idx%2**depth]); q=(q+.5)/2**depth
    levels=list(range(1,10)); a=boxcount(p,levels); b=boxcount(q,levels)
    return dict(n=len(p),levels=levels,fractal_counts=a,uniform_counts=b,
                 fractal_slope=slope(a[:5],levels[:5]),uniform_slope=slope(b[:5],levels[:5]),
                 fractal_fine_slope=slope(a[6:],levels[6:]),theory=float(np.log(3)/np.log(2)))
def heat():
    # u_t=D u_xx, periodic; first Fourier mode. Same nondimensional time.
    n=128; tau=.025; lam=.2; steps=round(tau*n*n/lam); tau_actual=steps*lam/n**2
    u0=np.sin(2*np.pi*np.arange(n)/n); rows=[]
    for L,D in ((.01,1e-6),(1.,.1),(1000.,50.)):
        dx=L/n; dt=lam*dx**2/D; u=u0.copy()
        for _ in range(steps): u+=lam*(np.roll(u,1)-2*u+np.roll(u,-1))
        amp=float(np.dot(u,u0)/np.dot(u0,u0)); rows.append(dict(L=L,D=D,t=dt*steps,amplitude=amp))
    return dict(N=n,tau=tau_actual,steps=steps,exact_amplitude=float(np.exp(-4*np.pi**2*tau_actual)),rows=rows)
def bridge():
    dt=.02; n=16; out=[]
    # identical undirected binary connectivity, different edge conductance.
    for w in (1.,.02):
        A=np.zeros((n,n))
        A[:8,:8]=1.; A[8:,8:]=1.; np.fill_diagonal(A,0)
        A[0,8]=A[8,0]=w
        lap=np.diag(A.sum(1))-A
        u=np.r_[np.ones(8)/8,np.zeros(8)]; t=0
        for k in range(200000):
            u-=dt*lap@u; t+=dt
            if u[8:].sum()>=.45: break
        out.append(dict(bridge=w,edges=int((A>0).sum()/2),time_to_right_mass_045=t,mass=float(u.sum()),right=float(u[8:].sum())))
    return out
def run():
    return dict(version="0.4",classification="synthetic_only",seed=SEED,geometry=fractal(np.random.default_rng(SEED)),diffusion=heat(),topology=bridge())
if __name__=="__main__": print(json.dumps(run(),indent=2,sort_keys=True))
