"""Original effects for the gold caption and the little orange character.
All times refer to the uncut 30 fps master. The input is the 58-second
effects mix in floating point. Nothing is added before 55.09 seconds.
"""
import numpy as np
from scipy import signal, ndimage

def add_outro(mix,F):
    if F!=48000 or np.shape(mix)!=(58*F,2):
        raise ValueError("Expected 58 seconds of 48 kHz stereo")
    t0=55.09
    start=round(F*t0)
    final=np.zeros((F*60,2),dtype=np.float64)
    final[:len(mix)]=mix
    old=final[start:]
    extra=np.zeros_like(old)
    times=t0+np.arange(len(old))/F
    tau=np.pi*2
    rng=np.random.default_rng(84468)
    def smooth(v):
        v=np.clip(v,0,1)
        return v*v*(3-2*v)
    def time(d):
        return np.arange(round(F*d))/F
    def ends(t,a,d):
        return smooth(t/a)*smooth((t[-1]-t)/d)
    def air(t,lo,hi):
        b=signal.butter(2,(lo,hi),fs=F,output='sos',btype='bandpass')
        y=signal.sosfilt(b,rng.standard_normal(len(t)))
        return y/(np.mean(y*y)**.5+1e-12)
    def place(at,y,side=0):
        i=round(F*at)-start
        if i<0:raise ValueError("Cue before 55.09 s")
        n=min(len(y),len(extra)-i)
        pan=(side+1)*np.pi/4
        extra[i:i+n,0]+=np.cos(pan)*y[:n]
        extra[i:i+n,1]+=np.sin(pan)*y[:n]
    def sweep(at,d,g,side,lo=180,hi=1650):
        t=time(d)
        e=np.sin(np.pi*t/d)**1.8
        y=air(t,lo,hi)*.75+air(t,hi,hi*2)*.24
        y*=1+.10*np.sin(tau*15*t)+.055*np.sin(tau*37*t)
        place(at,y*e*g,side)
    def plip(at,f,g,side,d=.124,bend=.63):
        t=time(d)
        x=t/d
        phi=tau*np.cumsum(f*(1+bend*(1-np.exp(-4.9*x))-.145*x))/F
        wave=(np.sin(phi)+.153*np.sin(1.99*phi+.35)*np.exp(-4.3*x)
              +.077*np.sin(3.04*phi+1.1)*np.exp(-7.2*x))
        y=wave+(.109*air(t,560,2850)+.055*air(t,2100,5750))*np.exp(-14*x)
        place(at,g*y*ends(t,.0028,.02)*np.exp(-4.55*x),side)
    def tap(at,g,side,pitch):
        t=time(.21)
        q=tau*np.cumsum(pitch*(1+.57*np.exp(-82*t)))/F
        w=.90*np.sin(q)+.26*np.sin(q*1.93+.28)*np.exp(-25*t)
        w+=.49*air(t,82,390)*np.exp(-7*t)+.32*air(t,530,1730)*np.exp(-68*t)
        place(at,g*w*ends(t,.004,.026)*np.exp(-24*t),side)
    # Keep the returning wave underneath the data. Fade it down briefly at
    # the caption for clarity and let the underlying V8 tail dry up gently.
    old*=(1-.55*smooth((times-t0)/.075)*(1-smooth((times-56.12)/.61)))[:,None]
    old*=(1-.64*smooth((times-56.32)/.70))[:,None]
    old*=(1-smooth((times-57.05)/.80))[:,None]
    sweep(55.102,.26,.077,-.07,152,1270)
    plip(55+5/30,249,.565,-.035,.227,1.11)
    plip(55.212,748,.138,.09,.083,.55)
    tap(55.363,.164,0,201)
    # A struck glass button: two separated, descending attacks, complex rim
    # overtones that decay much faster than the body and no accompaniment.
    def bell(at,f,g,p):
        t=time(1.64)
        phase=tau*f*t
        y=np.zeros_like(t)
        for r,a,dec,phase0 in [(1,.82,3.15,.04),(1.00164,.199,4.32,.1),
             (2.019,.135,6.28,.72),(2.934,.105,8.48,.38),
             (3.984,.062,10.95,.93),(5.28,.030,16.65,.57),(6.89,.012,28.9,1.25)]:
            y+=a*np.sin(r*phase+phase0)*np.exp(-dec*t)
        y+=.055*air(t,1570,5490)*np.exp(-150*t)
        place(at,g*y*ends(t,.0037,.098),p)
        # A little mechanical touch below the glass makes it sound struck.
        tap(at,.083,p,f*.317)
    bell(55.430,784.,.434,-.075)
    bell(55.760,659.255114,.474,.177)
    # The miniature mascot is close to the centre, just to its right.
    # A small upward peep, then two distinct, soft paw pads on the rim.
    sweep(56.068,.253,.051,.065,480,1990)
    plip(56.079,451,.207,.075,.124,.82)
    for at,pan,p,f,g in [(56.37,.035,247,651,1.),(56.51,.108,224,758,.92)]:
        tap(at,.184*g,pan,p)
        plip(at+.004,f,.107*g,pan,.077,-.135)
        sweep(at-.016,.092,.033,pan,603,3186)
    # Tiny dry rustles as the paws take weight and the body rises.
    sweep(56.59,.29,.049,.076,203,1250)
    sweep(56.665,.203,.026,.11,830,3090)
    sweep(56.853,.260,.041,.09,303,1620)
    sweep(56.96,.171,.022,.12,504,3000)
    # A very short air bubble under the platform floating into place.
    sweep(56.91,.301,.038,.208,580,2820)
    plip(57.012,645,.133,.188,.156,.64)
    tap(57.175,.101,.16,314)
    # Crouch and spring. The launch sound accelerates, descends more quietly
    # at the apex, and resolves with two padded impacts at the actual landings.
    sweep(57.226,.138,.036,.069,142,957)
    tap(57.261,.088,.079,147)
    tap(57.370,.126,.106,215)
    plip(57.377,280,.305,.113,.285,1.24)
    sweep(57.370,.352,.056,.116,161,1310)
    sweep(57.465,.250,.032,.134,703,2600)
    sweep(57.73,.244,.042,.164,305,2060)
    tap(57.970,.291,.160,159)
    plip(57.990,412,.124,.17,.105,-.169)
    sweep(57.958,.114,.045,.151,288,2430)
    sweep(58.063,.147,.022,.15,426,2056)
    tap(58.210,.162,.139,187)
    plip(58.222,480,.061,.154,.074,-.11)
    # Lift a paw, then three gentle swishing waves. The short bubbly smile
    # has no voice or tonal bed. A small cloth rustle finishes the gesture.
    sweep(58.276,.193,.041,.159,287,1667)
    plip(58.363,544,.213,.149,.159,.69)
    plip(58.440,913,.071,.172,.088,.53)
    for at,d,g,side in [(58.462,.217,.052,.14), (58.683,.202,.037,.209),
                         (58.914,.210,.049,.141),(59.136,.210,.035,.218),
                         (59.377,.211,.047,.154),(59.602,.222,.034,.209)]:
        sweep(at,d,g,side,352,2790)
    tap(59.811,.054,.15,221)
    # Seed the short room response with the V10 reference state so the
    # glass caption sound before the character enters stays identical.
    rng.bit_generator.state={'bit_generator': 'PCG64', 'state': {'state': 291930190268219849578450012108494652367, 'inc': 90010987163831162750176168096593550029}, 'has_uint32': 0, 'uinteger': 0}
    # Early small-room reflections and a diffuse tail limited to these effects.
    fx=extra.copy()
    for offset,g in [(.006,.067),(.013,-.037),(.024,.043),(.043,.027)]:
        k=round(offset*F)
        fx[k:]+=g*extra[:-k,::-1]
    for ch in range(2):
        t=time(.58)
        ir=(air(t,254,2330)+.28*air(t,1960,6120))*np.exp(-12*t)*ends(t,.013,.06)
        ir/=np.linalg.norm(ir)
        k=round(.009*F)
        fx[k:,ch]+=(.043+.085*smooth((times[k:]-56.35)/.22))*signal.fftconvolve(extra[:,ch],ir)[:len(extra)-k]
    outro_gain=1+.12*smooth((times-56.44)/.22)+.24*smooth((times-58.46)/.18)
    old+=fx*(outro_gain*ends(times-t0,.022,.128))[:,None]
    # Short, channel-linked peak protection. Untouched PCM up to 55.09 s.
    peak=ndimage.maximum_filter1d(np.max(abs(old),axis=1),size=535)
    w=np.hanning(471)
    trim=np.minimum(1,.762/np.maximum(peak,1e-8))
    old*=signal.fftconvolve(np.pad(trim,(235,235),mode='edge'),w/w.sum(),mode='valid')[:,None]
    return final
