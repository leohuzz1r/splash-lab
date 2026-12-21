"""Check all 450 evaluations and their representative poses, plus the original water positions of cases 66, 95 and 145."""
import csv,struct
from pathlib import Path
import numpy as np
data=list(csv.DictReader(Path('results.csv').open()))
assert len(data)==450
per=[]
for i,r in enumerate(data):
    n=i%3
    assert int(r['sheets'])==n and int(r['case'])==1+i//3
    assert (r['radius'],r['offset'])==(data[i-n]['radius'],data[i-n]['offset'])
    assert int(r['paper_center'])==[0,0,6][n]
    base=Path('cache')/f"{i//3+1:03}-{n}"
    a=np.loadtxt(base.with_suffix('.csv'),delimiter=',',skiprows=1)
    assert a.shape==(224,5) and np.array_equal(a[:,0],np.arange(116,340))
    assert np.isfinite(a).all()
    assert abs(float(r['water_peak'])-a[:,2].max())<.0001
    hits=a[a[:,3]>0,0]
    assert int(r['hit'])==bool(len(hits)) and int(r['first_step'])==(int(hits[0]) if len(hits) else -1)
    with base.with_suffix('.thumb').open('rb')as f:
        N,M,k=struct.unpack('<iii',f.read(12));xy=np.fromfile(f,'<f4').reshape(-1,2)
    assert N+M==2320 and M==n*34 and k==int(r['snapshot'])
    w=xy[1+M:,:].astype('float64')
    d=np.hypot(w[:,0]-100,w[:,1]-221)-24
    assert (d<=0).sum()==int(r['max_contacts'])==a[:,3].max()
    assert abs(d.min()-a[k-116,-1])<.0001
    case=int(r['case'])
    if case!=66 and not (case in [95,145] and n<2): continue
    with base.with_suffix('.bin').open('rb')as f:
        assert struct.unpack('<ii',f.read(8))==(N,M)
        q=np.fromfile(f,'<f4').reshape(340,N+M+1,2)
    assert np.array_equal(q[k],xy)
    points=q[116:,1+M:,:].astype('float64')
    distance=np.hypot(points[:,:,0]-100,points[:,:,1]-221)
    assert np.array_equal((distance<=24).sum(1),a[:,3])
    assert np.max(np.abs(points[:,:,1].max(1)-100-a[:,2]))<.0001
    assert int(r['first_step'])=={66:[-1,219,-1],145:[210,-1],95:[239,-1]}[case][n]
    if case==95 and n==1:
        k,i=np.unravel_index(points[:,:,1].argmax(),points[:,:,1].shape)
        assert k+116==251 and round(points[k,i,0],1)==-97.8
    print('Detail',case,n, r['water_peak'],r['first_step'])
for metric in ['peak','water_peak','archive_peak']:
    lows=[sum(float(r[metric])<float(t[metric]) for r,t in zip(data[n::3],data[::3])) for n in range(3)]
    print(metric,lows)
    assert lows==([0,76,115] if metric=='archive_peak' else [0,77,118])
for key in ['hit','high','archive_high']:
    summ=[sum(int(r[key])for r in data[n::3]) for n in range(3)]
    print(key,summ)
    if key=='hit':assert summ==[4,5,0]
assert [round(np.median([float(r["water_peak"]) for r in data[n::3]]),1) for n in range(3)]==[74,65.6,62.3]
print('All checks passed')
