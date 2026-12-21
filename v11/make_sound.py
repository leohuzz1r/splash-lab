"""Splash Lab 11. Sound effects only. 48 kHz stereo. All effects are produced locally.
Run python3 make_sound.py in the project directory. The cue times follow film.js.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from scipy.io.wavfile import write
F=48000
SECONDS=58
N=SECONDS*F
ENTRY=[frame/30 for frame in (150,420,653,1035,1464)]
CONTACTS=[(frame/30,pan,g) for frame,pan,g in (
 (255,.58,1.),(510,-.58,.96),(750,-.58,.93),
 (1140,-.58,1.0),(1536,0.,.62))]
TAU=2*np.pi
rng=np.random.default_rng(463952)
ur=rng.uniform
def zeros(): return np.zeros((N,2))
def time(d):return np.arange(round(d*F))/F
def hz(m):return 440*2**((m-69)/12)
def smooth(x):
    c=np.clip(x,0,1)
    return c*c*(3-2*c)
def gate(t,a,d):return smooth(t/a)*smooth((t[-1]-t)/d)
def filt(y,a,b,n=2):
    return signal.sosfilt(signal.butter(n,(a,b),btype='bandpass',fs=F,output='sos'),y,axis=0)
def air(t,a,b):
    x=filt(rng.standard_normal(len(t)),a,b)
    return x/(np.sqrt(np.mean(x*x))+1e-10)
def undulate(t,rate,lo=.3,hi=1.3):
    tt=np.arange(0,t[-1]+2/rate,1/rate)
    return np.interp(t,tt,ur(lo,hi,len(tt)))
def fm(f):return np.sin(np.cumsum(f)*(TAU/F))
def put(at,y,pan=0):
    i=round(at*F)
    if i<0:y=y[-i:];i=0
    n=min(len(y),N-i)
    if n<=0:return
    a=(np.clip(pan,-1,1)+1)*np.pi/4
    bus[i:i+n,0]+=np.cos(a)*y[:n];bus[i:i+n,1]+=np.sin(a)*y[:n]
def normalize(y):return y/(np.sqrt(np.mean(y**2))+1e-10)
def loud(y):
    # K-weight the stereo channels, gate 400 ms blocks in 100 ms hops.
    a=signal.lfilter([1.53512486,-2.69169619,1.19839281],[1,-1.69065929,.73248077],y,axis=0)
    a=signal.lfilter([1,-2,1],[1,-1.99004745,.99007225],a,axis=0)
    b=np.convolve((a*a).sum(axis=1).reshape(-1,4800).mean(axis=1),np.ones(4)/4,mode='valid')
    b=b[b>10**((-70+.691)/10)]
    if not len(b):return -np.inf
    return -.691+10*np.log10(b[b>np.mean(b)*.1].mean())
def gain(y,db):
    val=loud(y)
    if not np.isfinite(val):return y
    return y*10**((db-val)/20)
def room(y,wet,rt,delay,bright):
    out=y.copy()
    for dt,l in [(.006,.103),(.015,-.067),(.028,.048),(.041,.033)]:
        k=int(dt*F)
        out[k:]+=l*y[:-k,::-1]
    for c in (0,1):
        t=time(1.18*rt)
        ir=(air(t,185,1300)*np.exp(-6.6*t/rt)+.85*air(t,1100,bright)*np.exp(-10.1*t/rt))*gate(t,.031,.031)
        ir/=np.sqrt(np.sum(ir*ir))
        k=int(delay*F)
        out[k:,c]+=wet*signal.fftconvolve(.84*y[:,c]+.16*y[:,1-c],ir)[:N-k]
    return out
def glass(at,m,g,side):
    f=hz(m)
    t=time(1.9)
    q=TAU*f*t
    y=(.65*np.sin(q)+.35*np.sin(1.002*q))+.17*np.sin(3.974*q)*np.exp(-10*t)+.071*np.sin(6.025*q)*np.exp(-21*t)
    put(at,g*y*gate(t,.0055,.08)*np.exp(-3.1*t)*(1+.10*np.sin(28*t)),side)

# Start the procedural effects at exactly the same random state as V7.
# Keep each footfall, cloth sound, spray and double glass drop intact.
rng.bit_generator.state={"bit_generator": "PCG64", "state": {"state": 314655744569334705517561814192146502268, "inc": 229283061638470578197137943165192157497}, "has_uint32": 0, "uinteger": 0}
def brush(at,d,vol,side,sheet):
    t=time(d)
    e=gate(t,d*.30,d*.57)*undulate(t,34)*undulate(t,9)
    y=air(t,250,830)*.81+air(t,780,1920)*.44+air(t,3100,8000)*.12
    if sheet:y=.35*y+.23*air(t,1450,5400)
    put(at,vol*y*e,side)
    if sheet:
        for i in range(24):
            a=time(ur(.004,.031))
            put(at+ur(0,d),vol*ur(.07,.25)*air(a,800,ur(2800,7600))*np.hanning(len(a)),side+ur(-.11,.11))
def knock(at,f,g,pan):
    t=time(.35)
    y=.81*fm(f*(1+.48*np.exp(-88*t)))+.41*air(t,73,268)
    y+=.41*air(t,330,950)*np.exp(-64*t)
    put(at,g*y*gate(t,.003,.012)*np.exp(-21*t),pan)
def step(at,g):
    t=time(.17)
    knock(at,103,g,.28)
    put(at+.017,g*.21*air(t,610,1640)*gate(t,.005,.025)*np.exp(-27*t),.44)
bus=zeros()

step(.23,.21)
step(.738,.16)
brush(.18,.67,.037,.19,False)
brush(.85,.76,.042,.30,False)
brush(1.27,.61,.064,.36,False)
knock(1.594,97,.47,.23)
for d,f,v in [(0,331,.12),(.026,490,.08),(.044,620,.06),(.075,330,.074)]:
    t=time(.304)
    y=.85*np.sin(TAU*f*t)+.32*np.sin(TAU*1.674*f*t)+.19*air(t,710,3400)*np.exp(-184*t)
    put(1.60+d,v*y*np.exp(-23*t)*gate(t,.001,.05),.25)
# The one-sheet brush follows the right, left and center position across the edit.
for j,(at,entry) in enumerate(zip((4.,13.,21.,33.,48.),ENTRY)):
    brush(at-.245,.48,.091,(.32,.32,.32,-.32,0.)[j],True)
    if j>=3:brush(at-.14,.65,.081,.43,True)
    t=time(.46)
    put(entry-.448,.035*air(t,115,730)*gate(t,.34,.15),.08)
for at in [28.,43.,48.,53.16]:
    brush(at-.234,.32,.065,-.04,True)
    if at not in (28.,43.):continue
    for i in range(8):
        t=time(.075)
        f=422+34*i
        y=(.66*np.sin(TAU*f*t)+.23*air(t,640,2830))*gate(t,.001,.02)*np.exp(-116*t)
        put(at+.064+i*.047,ur(.091,.147)*y,-.42+i*.12)
foley=room(filt(bus,52,9500),.25,.71,.008,3900)
def bubble(at,f,g,pan,life=1.,bend=None):
    # A near-surface bubble's fundamental falls with increasing radius.
    tau=.018*life*(530/f)**.58*ur(.83,1.14)
    t=time(6.0*tau)
    if bend is None:bend=ur(.06,.29)
    phi=np.cumsum(f*(1+bend*(1-np.exp(-t/(tau*.76)))))*TAU/F
    y=np.sin(phi)+.085*np.sin(2.004*phi)*np.exp(-1.1*t/tau)
    y+=.07*rng.standard_normal(len(t))*np.exp(-1.38*t/tau)
    put(at,g*y*gate(t,.095*tau,.002)*np.exp(-t/tau),pan)
def tumbling(at,d,g,pan,deep):
    # Impact trough, surface breakup and airy spray.
    t=time(d)
    for low,high,a,r,tail in [(45,146,.42,.028,.24),(102,470,.63,.065,.26),(318,1280,.44,.087,.24),
                              (760,3080,.21,.115,.24),(2350,7190,.115,.17,.23)]:
        env=gate(t,r*d,.2*d)*np.exp(-t/(tail*d))*undulate(t,ur(11,31)/d)*undulate(t,ur(53,98)/d,.4,1.3)
        put(at,air(t,low/deep,high/deep)*a*g*env,pan+ur(-.11,.11))
    for _ in range(round(118*d)):
        f=ur(265,4010)/deep
        lag=rng.beta(1.29,3.57)
        bubble(at+d*lag,f,g*ur(.073,.385)*np.exp(-lag*1.85),pan+ur(-.28,.28),1.23)
    for _ in range(round(38*d)):
        u=rng.beta(1.52,3.7)
        tt=time(ur(.005,.030))
        f=ur(790,3800)/deep
        put(at+d*u,g*ur(.027,.15)*air(tt,f*.63,f*1.67)*np.hanning(len(tt))*np.exp(-u*1.5),pan+ur(-.23,.23))

def spray(at,shift,tilt,duration):
    for side,lag,deep in [(-.39,.0,shift),(.39,.007,1.91-shift)]:
        w=1+tilt*np.sign(side)
        knock(at+lag,75/deep,.32*w,side)
        t=time(.15)
        put(at+lag,.135*w*air(t,510,4550)*np.exp(-47*t)*gate(t,.003,.01),side)
        tumbling(at+lag,1.21*duration,.32*w,side,deep)
        tumbling(at+.235+lag,1.58*duration,.215*w,side,.82*deep)
        for q,f,g in [(.052,194,.24),(.10,338,.19),(.218,479,.14),(.376,231,.155),(.51,771,.107),
                        (.774,327,.125),(.92,520,.114),(1.21,790,.108)]:
            bubble(at+q*ur(.94,1.05),f/deep*ur(.95,1.07),g*w,side,1.17)
    tumbling(at+1.18,1.45,.101,.09,.89)
    tumbling(at+2.48,1.28,.106,-.065,1.14)
    tumbling(at+3.83,1.42,.076,.11,.83)
    for _ in range(67):
        d=ur(.53,5.88)
        t=time(.032)
        gain=ur(.042,.16)*(1-.7*d/6)
        pan=ur(-.7,.7)
        put(at+d,.18*gain*air(t,910,4350)*np.exp(-136*t)*gate(t,.0007,.003),pan)
        bubble(at+d+.003,ur(430,2250),gain,pan,1.22)
    for d,f,a in [(1.38,632,.094),(1.752,418,.096),(2.58,450,.116),(3.55,718,.094),(4.5,630,.079),(5.31,930,.049)]:
        bubble(at+d,f*ur(.9,1.1),a,ur(-.42,.34),1.56)
bus=zeros()
for at,shape in zip(ENTRY,[(.91,.07,1.),(1.05,-.11,.91),(.93,-.06,1.09),(1.09,-.17,1.06)]):
    spray(at,*shape)
at=ENTRY[-1]
knock(at,87,.161,.01)
tumbling(at,.94,.118,.02,1.09)
tumbling(at+.66,1.31,.071,-.18,1.01)
for lag,h in [(0.037,269),(.116,385),(.214,579),(.35,440),(.81,324),(1.31,630),(1.78,277),(2.96,433),(3.63,628)]:
    bubble(at+lag,h,.107*np.exp(-lag*.23),ur(-.41,.44),1.19)
water=room(filt(bus,44,9800),.28,.95,.009,5450)
bus=zeros()
for at,side,weight in CONTACTS:
    # Short glass transients belong only to the two tears on contact.
    for lag,f,m,pan,g in [(0.,622,74,side*.71,weight),(.146,840,81,side*1.05,.82*weight)]:
        t=time(.051)
        put(at+lag,.055*g*air(t,750,3870)*gate(t,.0014,.003)*np.exp(-162*t),pan)
        bubble(at+lag+.001,f,.37*g,pan,1.42,.36)
        bubble(at+lag+.025,f*1.82,.081*g,pan,1.24,.14)
        glass(at+lag+.005,m,.108*g,pan)
cues=room(filt(bus,155,7770),.257,1.14,.016,5600)

# Optional local stems for level matching. They are not inputs to this program.
def stem(name,y):
    if os.environ.get('STEMS')=='1':
        write(str(Path('cache')/('stem_'+name+'.wav')),F,y.astype('float32'))
stem('foley',gain(foley,-27.2))
stem('cue',gain(cues,-22.7))
stem('water',gain(water,-19.6))
# Additional short, dry cues. Never lay down a continuous pitched bed.
def swipe(at,d,vol,start,end,low=132,high=1510):
    t=time(d);q=t/d
    a=(.82*air(t,low,high)+.25*air(t,high,high*2.7))*np.sin(np.pi*q)**1.65
    a*=vol*undulate(t,16,.7,1.1)
    put(at,a*(1-q),start)
    put(at,a*q,end)
def tab(at,g,side=0):
    # Damped fingertip contact with a flat surface.
    t=time(.095)
    y=(air(t,175,640)+.4*air(t,820,2200))*np.exp(-66*t)
    y+=.28*air(t,2000,7350)*np.exp(-172*t)
    put(at,g*y*gate(t,.0011,.007),side)
def small_spray(at,vol,pan):
    for _ in range(14):
        d=ur(0,.072)
        t=time(ur(.01,.047))
        w=air(t,ur(710,1640),ur(3300,7200))
        put(at+d,vol*ur(.12,.63)*np.exp(-16*d)*np.hanning(len(t))*w,pan+ur(-.16,.16))
bus=zeros()
swipe(.012,.59,.091,-.53,-.26,165,1020)
swipe(1.963,.53,.088,.36,.25,162,1850)
bubble(2.097,493,.42,.34,.96,.36)
tab(2.162,.099,-.48)
swipe(2.126,.666,.064,-.56,.41,410,1630)
tab(2.707,.068,.39)
# Cut, air movement on push-in, label and return; use the position of each hit.
for i,(at,entry,finish) in enumerate(zip([4,13,21,33,48],ENTRY,[13,21,28,43,58])):
    hit,pan,w=CONTACTS[i]
    swipe(at-.089,.24,.144,-.09,.12,103,670)
    swipe(entry-.36,.358,.132,0,0,126,900)
    if i!=4:
        swipe(hit-1.81,1.36,.042,pan*.15,pan*.49,108,650)
        swipe(hit+.608,.33,.039,-.19,.13,215,1190)
        tab(hit+.739,.145,-pan*.42)
        swipe(finish-1.83,1.03,.031,.11,-.12,138,750)
tab(24.426,.184,.45)
for at in (28.,43.):
    # Row-by-row motion of the mosaic, followed by the caption.
    for j in range(10):tab(at+.078+.042*j,.036,ur(-.3,.3))
    swipe(at+.535,.342,.083,-.3,.20,193,1216)
    tab(at+.705,.221)
swipe(52.603,.57,.15,-.12,.23,97,1020)
tab(53.065,.24,.15)
swipe(53.167,.31,.085,.1,.40,218,1610)
tab(53.342,.135,.25)
action=room(filt(bus,68,8400),.14,.45,.007,4120)

# A little spray behind each double drop makes the avatar contact feel wet.
bus=zeros()
for hit,pan,g in CONTACTS:
    small_spray(hit,.113*g,pan)
    bubble(hit+.067,398*ur(.86,1.16),.209*g,pan,.81,.24)
    small_spray(hit+.124,.044*g,pan)
touch=room(filt(bus,126,9440),.16,.37,.009,4240)

# Falling liquid continues to move after the first splash. Modulate a separate
# water return using the measured downward motion above the original surface.
def wash(case,n,keys,side,volume):
    q=np.fromfile('cache/%03d-%d.bin'%(case,n),offset=8,dtype='<f4').reshape(340,2321,2)
    y=q[:,1+34*n:,1].astype(float)
    vy=np.gradient(y,axis=0)
    down=np.sum(np.maximum(-vy,0)**1.55*np.clip((y-88)/31,0,1),axis=1)
    down=ndimage.gaussian_filter1d(down,3)
    down=(down/(np.max(down)+1.e-8))**.65
    frames,steps=np.array(keys).T
    t=time((frames[-1]-frames[0])/30)
    env=np.interp(np.interp(t*30+frames[0],frames,steps),np.arange(340),down)
    env=(.18+.82*env)*gate(t,.35,.44)*volume
    k=frames[0]/30
    f=air(t,148,593)*.73+air(t,595,1850)*.31+air(t,2150,5030)*.077
    f*=undulate(t,7,.24,1.26)*undulate(t,47,.38,1.12)
    put(k,f*env,side)
    for _ in range(int(t[-1]*40)):
        i=int(ur(0,len(t)))
        pitch=ur(288,1880)
        bubble(k+t[i],pitch,env[i]*ur(.13,.87),side+ur(-.15,.15),ur(.49,1.21))
bus=zeros()
for case,ns,keys,v in [
 (66,[0,1],[(271,227),(301,244),(340,287),(374,339)],.108),
 (145,[0,1],[(528,221),(563,245),(615,339)],.096),
 (95,[0,1],[(760,244),(776,251),(796,254),(831,339)],.099),
 (66,[1,2],[(1155,225),(1198,244),(1236,284),(1272,339)],.111),
 (66,[0,1,2],[(1550,225),(1595,246),(1647,262),(1689,286),(1738,339)],.066)]:
    for n,side in zip(ns,np.linspace(-.42,.42,len(ns))):
        wash(case,n,keys,side,v*(.74 if n==2 else 1.))
# Return to a calm surface at the end of a case. On the three-up replay,
# distribute the extra splash over L/C/R; tear cues are kept in the middle.
for x,q,w in [(-.43,1.07,.079),(0,.96,.095),(.43,1.13,.061)]:
    tumbling(48.805,.96,w,x,q)
    tumbling(49.32,1.64,.48*w,x,.95*q)
    tumbling(50.64,1.9,.26*w,x,q)
for z,side,f,g in [(12.36,.29,544,.10),(20.15,-.35,694,.092),(27.46,.27,639,.091),
                    (42.37,-.21,525,.081),(54.57,.07,632,.045),(56.98,-.06,522,.078)]:
    bubble(z,f,g,side,1.45)
    small_spray(z,.29*g,side)
returns=room(filt(bus,79,8210),.18,.61,.011,4540)
t=time(SECONDS)
# The falloffs leave breathing room while reading the tables.
w=gain(water,-18.1)
f=gain(foley,-22.4)
c=gain(cues,-20.4)
a=gain(action,-26.1)
r=gain(returns,-24.7)
v=gain(touch,-24.5)
for hit,side,weight in CONTACTS:
    env=np.exp(-((t-hit-.094)/.234)**2)[:,None]
    w*=1-.41*env
    r*=1-.31*env
w*=1+.62*smooth((t-48.40)/.32)[:,None]
c*=1+.26*smooth((t-50.7)/.32)[:,None]
# Tame the four close-up attacks independently from the sustained splash.
# Give the closing caption a softer wash than the close-ups.
for entry in ENTRY[:4]:
    w*=1-.135*np.exp(-((t-entry-.12)/.33)**2)[:,None]
c*=.87
r*=1-.365*smooth((t-52.6)/1.34)[:,None]
a*=1-.28*smooth((t-52.18)/.40)[:,None]
mix=filt(w+f+c+a+v+r,42,14700)*gate(t,.014,1.08)[:,None]
# Linked compressor and short look-ahead peak control.
rms=np.sqrt(np.maximum(1e-9,ndimage.uniform_filter1d(np.mean(mix*mix,axis=1),size=round(.26*F))))
comp=np.clip((.070/rms)**.207,.68,1.31)
mix*=ndimage.uniform_filter1d(comp,size=round(.15*F))[:,None]
def limit(y):
    high=ndimage.maximum_filter1d(np.max(abs(y),axis=1),size=817)
    trim=np.minimum(1,.776/np.maximum(high,1e-8))
    win=np.hanning(813)
    return y*signal.fftconvolve(np.pad(trim,(406,406),mode='edge'),win/win.sum(),mode='valid')[:,None]
for _ in range(3):mix=limit(gain(mix,-15.94))
print("Level %.2f LUFS, peak %.2f dBFS"%(loud(mix),20*np.log10(abs(mix).max())))
assert mix.shape==(F*58,2) and np.max(abs(mix))<.8
from outro_audio import add_outro
out=add_outro(np.rint(mix*32767)/32768.,F)
assert out.shape==(60*F,2) and np.max(abs(out))<.8
write(Path(__file__).resolve().with_name('mix.wav'),F,np.rint(out*32768).astype('<i2'))
