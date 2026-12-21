#!/usr/bin/env python3
"""V11 delivery check. Usage: qa11.py FULL.mp4 PREVIEW.mp4 mix.wav
Only reads files; requires ffprobe/ffmpeg, NumPy and SciPy. Nonzero exit on failure.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

FS = 48000
FPS = 30
CUES = [
    (52.60, "panel starts shrinking"), (53.065,"stats appear"),
    (53.342, "data caption transition"), (55+5/30, "caption spring"),
    (55.43, "ding"), (55.76, "dong"), (56.07, "peek"),
    (56.37, "first paw"), (56.51, "second paw"), (56.59, "climb"),
    (56.91, "platform rises"), (57.012, "platform pop"), (57.175, "platform settles"),
    (57.23, "crouch"), (57.37, "jump"), (57.73, "apex"),
    (57.97, "landing"), (58.21, "rebound"), (58.363, "smile"),
    (58.462, "wave 1 out"), (58.683, "wave 1 back"),
    (58.914, "wave 2 out"), (59.136, "wave 2 back"),
    (59.377, "wave 3 out"), (59.602, "wave 3 back"), (59.811, "wave settles")
]
errors = []

def check(ok, msg):
    if not ok:
        errors.append(msg)
        print("  FAIL", msg, flush=True)

def run(argv):
    p = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True)
    if p.returncode:
        raise RuntimeError(" ".join(map(str,argv)) + "\n" + p.stderr.decode(errors='replace')[-2200:])
    return p

def examine(path, sec):
    packets = 'packet=stream_index,pts,dts,duration,flags,data_hash'
    streams = 'stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,sample_rate,channels,duration,start_time,time_base,nb_frames'
    r = run(['ffprobe','-v','error','-show_streams','-show_format','-show_packets','-show_data_hash','sha256','-show_entries',
             streams + ':format=duration,start_time:' + packets,'-of','json',str(path)])
    info = json.loads(r.stdout)
    v, = [s for s in info['streams'] if s['codec_type']=='video']
    a, = [s for s in info['streams'] if s['codec_type']=='audio']
    vp = [p for p in info['packets'] if p['stream_index']==v['index']]
    ap = [p for p in info['packets'] if p['stream_index']==a['index']]
    name = path.name
    print(f"\n{name} | {v['codec_name']} {v['width']}x{v['height']} {v['avg_frame_rate']} fps | {len(vp)} video packets | {a['codec_name']} {a['sample_rate']} Hz, {a['channels']} ch",flush=True)
    check(v['codec_name']=='h264' and (v['width'],v['height'])==(1920,1080),name+' wrong video format')
    for key in ('avg_frame_rate','r_frame_rate'):
        check(Fraction(v[key])==FPS,name+' '+key+' '+v[key])
    check(len(vp)==sec*FPS, name+' video packet count')
    if v.get('nb_frames','N/A')!='N/A':
        check(int(v['nb_frames'])==sec*FPS,name+' declared frame count')
    check(int(a['sample_rate'])==FS and a['channels']==2,name+' wrong audio format')
    for s,what,tol in [(v,"video",0.00025),(a,"audio",0.022),(info['format'],"container",0.022)]:
        d=float(s['duration'])
        t=float(s['start_time'])
        print(f"  {what} start={t:.6f}s duration={d:.6f}s")
        check(abs(d-sec)<=tol,name+' '+what+' duration mismatch')
        check(abs(t)<0.001,name+' '+what+' nonzero start')
    vt=float(Fraction(v['time_base']))
    at=float(Fraction(a['time_base']))
    # B-frames reorder decode packets. Require monotone DTS and a complete CFR PTS lattice.
    check(all(int(x['dts'])<int(y['dts']) for x,y in zip(vp,vp[1:])),name+' non-monotone video DTS')
    vp.sort(key=lambda p:int(p['pts']))
    err=max(abs(int(p['pts'])*vt-i/FPS) for i,p in enumerate(vp))
    check(err<=max(1e-6,vt*.51),name+f' irregular video PTS, max error {err:.7f}s')
    check(all(abs(int(p['duration'])*vt-1/FPS)<max(.000001,vt*1.01) for p in vp),name+' wrong video frame durations')
    # Negative timestamps for priming are legal. The audible stream must cover t=0 through the end.
    first=int(ap[0]['pts'])*at
    last=(int(ap[-1]['pts'])+int(ap[-1]['duration']))*at
    gap=max(abs(int(y['pts'])-int(x['pts'])-int(x['duration'])) for x,y in zip(ap,ap[1:]))
    check(gap<=1,name+f' audio PTS discontinuity {gap} ticks')
    check(first<=1/FS and abs(last-sec)<.022,name+' audio timestamp coverage')
    print(f'  PTS max video error {err*1e6:.3f} us, max audio gap {gap} ticks, raw audio coverage [{first:.6f}, {last:.6f}]s')
    return [p['data_hash'] for p in vp]

def framehashes(path,start):
    argv=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','4','-ss',str(start),'-i',str(path),'-map','0:v:0','-an','-frames:v','240','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']
    rows=run(argv).stdout.decode().splitlines()
    return [s.rsplit(',',1)[-1].strip() for s in rows if s.strip() and not s.lstrip().startswith('#')]

def same_picture(full,clip,p1,p2):
    tail=p1[52*FPS:]
    exact=(tail==p2 and len(tail)==240 and all(h.startswith('SHA256:') and len(h)==71 for h in tail))
    if exact:
        print('\nPicture PASS. 240/240 H.264 SHA-256 packet hashes match in PTS order.')
        print('  Hash of ordered digest list:',hashlib.sha256(('\n'.join(tail)).encode()).hexdigest(),flush=True)
        return
    print('\nPacket payloads differ, comparing SHA-256 hashes of decoded frames.',flush=True)
    raw1=framehashes(full,52); raw2=framehashes(clip,0)
    bad=[i for i,(x,y) in enumerate(zip(raw1,raw2)) if x!=y]
    ok=(len(raw1)==len(raw2)==240 and not bad)
    check(ok,f'picture check, lengths={len(raw1)}/{len(raw2)}, mismatches={len(bad)}, first indices={bad[:8]}')
    if ok:print('Picture PASS. 240/240 decoded frames match.')

def loudness(path):
    p=run(['ffmpeg','-nostdin','-hide_banner','-nostats','-v','info','-i',str(path),'-map','0:a:0','-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'])
    s=p.stderr.decode(errors='replace').split('Summary:')[-1]
    I=float(re.search(r'\bI:\s*([-+0-9.inf]+)\s*LUFS',s)[1])
    pk=float(re.search(r'\bPeak:\s*([-+0-9.inf]+)\s*dB',s)[1])
    LRA=float(re.search(r'\bLRA:\s*([0-9.]+)\s*LU',s)[1])
    print(f'\nFull mix integrated {I:.1f} LUFS | LRA {LRA:.1f} LU | true peak {pk:.1f} dBTP',flush=True)
    check(np.isfinite(I) and np.isfinite(pk) and pk<0, 'invalid full loudness or clipped true peak')
    if abs(I+16)>1.0 or pk>-1.0:
        print('  NOTE: compare levels against the previous -16.0 LUFS, -2.1 dBTP master.')

def audio(path,sec):
    data=run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-vn','-c:a','pcm_f32le','-f','f32le','-']).stdout
    y=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    print(f'  {path.name}: {len(y)} decoded sample frames, padding {len(y)-FS*sec}')
    check(FS*sec<=len(y)<FS*sec+1024,path.name+' decoded sample count outside AAC padding')
    check(np.isfinite(y).all(),path.name+' nonfinite decoded PCM')
    return y[:FS*sec].astype(np.float64)

def offset(original,track,sec,begin):
    # Use both channels independently, without time-stretching. A positive lag
    # means the decoded effect is late relative to the source WAV.
    center=round(sec*FS); pad=round(.096*FS)
    left=center-round(.020*FS)
    right=min(center+round(.135*FS),60*FS-pad)
    ref=original[left:right]
    local=left-begin*FS
    y=track[local-pad:local+len(ref)+pad]
    if len(y)!=len(ref)+2*pad:raise ValueError('insufficient audio for '+str(sec))
    ref=ref-ref.mean(axis=0)
    numerator=sum(correlate(y[:,ch],ref[:,ch],method='fft',mode='valid') for ch in (0,1))
    csum=np.vstack((np.zeros(2),np.cumsum(y,axis=0)))
    pwr=np.r_[0.,np.cumsum(np.sum(y*y,axis=1))]
    n=len(ref)
    var=pwr[n:]-pwr[:-n]-np.sum((csum[n:]-csum[:-n])**2,axis=1)/n
    rho=numerator/np.sqrt(np.maximum(1e-28,np.sum(ref*ref)*var))
    k=int(np.argmax(rho))
    return k-pad,float(rho[k])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for label in ('full','preview','mix'):
        parser.add_argument(label,type=Path)
    a=parser.parse_args()
    for path in (a.full,a.preview,a.mix):
        if not path.is_file(): raise FileNotFoundError(path)
    full=examine(a.full,60)
    preview=examine(a.preview,8)
    same_picture(a.full,a.preview,full,preview)
    loudness(a.full)
    fs,ref=wavfile.read(str(a.mix))
    if fs!=FS or ref.shape!=(60*FS,2):raise ValueError('mix.wav must be 60 s stereo, 48000 Hz')
    ref=ref.astype(np.float64)
    if not np.isfinite(ref).all() or np.max(np.abs(ref))==0:raise ValueError('invalid mix.wav')
    y=audio(a.full,60)
    z=audio(a.preview,8)
    print('\nCue onset comparison against mix.wav. Positive lag means late.')
    print(' time (s) event                    full lag (ms)    rho     preview lag (ms)    rho')
    maxlag=0;lowest=1.
    for sec,name in CUES:
        lag1,r1=offset(ref,y,sec,0)
        lag2,r2=offset(ref,z,sec,52)
        print(f' {sec:8.4f} {name:<24} {lag1/48:+10.4f}      {r1:.5f}    {lag2/48:+10.4f}       {r2:.5f}')
        maxlag=max(maxlag,abs(lag1),abs(lag2));lowest=min(lowest,r1,r2)
        for label,lag,rho in [('full',lag1,r1),('preview',lag2,r2)]:
            check(abs(lag)<48 and rho>.96, f'{label} {name} lag {lag} samples, rho={rho:.6f}')
    print(f'  {len(CUES)} cues x 2 files, worst absolute lag {maxlag} samples ({maxlag/48:.4f} ms), min corr {lowest:.6f}')
    if errors:
        print('\nFAIL: '+str(len(errors))+' check(s).',flush=True)
        return 1
    print('\nPASS: V11 format, timestamps, preview picture, peak and audio alignment.',flush=True)
    return 0

if __name__=='__main__':
    sys.exit(main())
