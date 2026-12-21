"""Re-run the 150 paired validation inputs from noclipepe/poseidons-kiss.
Only original visualisation, measurement and automation here. Supply the upstream part-2-paper directory.
"""
import os,math,sys,csv,struct,tempfile,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
CACHE=Path('cache')
DT=1.5
IMPACT=math.sqrt(230/4905)*1000
FIRST=math.ceil(IMPACT/DT)
LAST=339
X=100
R=24
H=197+R
def inputs(folder):
    prof=np.loadtxt(folder/'profiles.csv',delimiter=',')[0].tolist()
    val=[r for r in csv.DictReader((folder/'trials.csv').open()) if r['stage']=='validation']
    assert len(val)==450
    return prof,sorted(val,key=lambda r:(int(r['case']),int(r['sheets'])))
def compile_solver(folder):
    CACHE.mkdir(exist_ok=True)
    subprocess.run(['g++','-std=c++17','-O3','-ffast-math',folder/'strip.cpp','-o',CACHE/'strip'],check=True)
def trajectory(prof,row):
    n=int(row['sheets']);k=int(row['case'])
    fields=prof+[row['drop_offset_mm'],row['radius_mm'],row['sheet_center_mm'],51*n]
    with tempfile.TemporaryDirectory()as d:
        temp=Path(d)/'frame'
        out=subprocess.check_output([CACHE/'strip',temp],input=' '.join(map(str,fields)).encode()).split()
        with temp.open('rb')as f:
            N,M=np.fromfile(f,'<i4',2);idx=np.fromfile(f,'<i4',M)
            raw=np.fromfile(f,'<f4').reshape(340,1+N*4)
    assert M==n*34 and np.isfinite(raw).all()
    mask=np.ones(N,bool);mask[idx]=False
    pts=raw[:,1:].reshape(340,N,4)[:,:,:2]
    w=pts[:,mask,:].copy()
    sheet=pts[:,idx,:].copy()
    ball=np.column_stack([np.full(340,float(row['drop_offset_mm']),np.float32),raw[:,0]])
    return w,sheet,ball,float(out[0]),int(out[1])
def evaluate(prof,row,save=False):
    n=int(row['sheets']);k=int(row['case'])
    w,s,b,peak,hi=trajectory(prof,row)
    water_peak=w[:,:,1].max(axis=1)-100
    d=(w[:,:,0]-X)**2+(w[:,:,1]-H)**2
    count=(d<=R**2).sum(axis=1)
    hit=np.flatnonzero(count)
    snap=int(np.argmax(count*1e6-d.min(axis=1)))
    assert snap>=FIRST-2 and (not len(hit) or hit[0]>=FIRST)
    def pack(t):
        return np.concatenate((b[t,None,:],s[t],w[t]),axis=-2).astype('<f4',copy=False)
    key=CACHE/f'{k:03}-{n}'
    with key.with_suffix('.thumb').open('wb')as f:
        f.write(struct.pack('<iii',w.shape[1],s.shape[1],snap));f.write(pack(snap).tobytes())
    if save:
        with key.with_suffix('.bin').open('wb')as f:
            f.write(struct.pack('<ii',w.shape[1],s.shape[1]));f.write(pack(slice(None)).tobytes())
    with key.with_suffix('.csv').open('w')as f:
        f.write('step,relative_ms,water_mm,contacts,gap_mm\n')
        for i in range(FIRST-29,340):
            f.write(f'{i},{i*DT-IMPACT:.4f},{water_peak[i]:.5f},{count[i]},{math.sqrt(d[i].min())-R:.4f}\n')
    return dict(case=k,sheets=n,radius=row['radius_mm'],offset=row['drop_offset_mm'],paper_center=row['sheet_center_mm'],peak=peak,archive_peak=row['peak_mm'],high=int(hi>=3),archive_high=int(float(row['max_simultaneous_markers_at_97mm'])>=3),water_peak=round(float(water_peak.max()),5),hit=int(len(hit)>0),first_step=int(hit[0]) if len(hit) else -1,max_contacts=int(count.max()),min_gap=round(float(np.sqrt(d.min()))-R,4),snapshot=snap)
def solve(folder):
    prof,rows=inputs(folder)
    compile_solver(folder)
    with ThreadPoolExecutor(int(os.environ.get('JOBS','5')))as pool:
        allrows=[]
        for r in pool.map(lambda row:evaluate(prof,row), rows):
            allrows.append(r)
            if len(allrows)%45==0: print(len(allrows),flush=True)
    with open('results.csv','w',newline='')as f:
        wr=csv.DictWriter(f,fieldnames=allrows[0]);wr.writeheader();wr.writerows(allrows)
    for n in range(3):
        a=allrows[n::3]
        print(n,'wet',sum(q['hit']for q in a),'high',sum(q['high']for q in a),'lower',sum(z['peak']<q['peak']for z,q in zip(a,allrows[::3])))
    for i in range(150):
        a,c,z=allrows[3*i:3*i+3]
        if c['hit'] or i==65: print(i+1,[(int(r['water_peak']),r['first_step'],r['max_contacts']) for r in (a,c,z)])
if __name__=='__main__':solve(Path(sys.argv[1]))
