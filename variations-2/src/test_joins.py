"""Test clip: the new joins, on the first score (its frames 184 to 1152). 968 frames, 40 s."""
import numpy as np,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
N=968; R=np.deg2rad
def zoom(z,ax,ay,dx=0.,dy=0.): return np.array([[z,0,ax*(1-z)+dx],[0,z,ay*(1-z)+dy]])
T2=lambda x,y:np.array([[1.,0,x],[0,1.,y]])
R180=np.array([[-1.,0,W],[0,-1.,H]])
G=dict(bolt=dict(b=.06,w=1.,g=1.05),silver=dict(b=.13,w=.97,g=1.1,sat=1.1),valley=dict(b=.10,w=.92,g=1.12,sat=1.12),pine=dict(b=.03,w=1.,g=1.05),eye=dict(b=.16,w=.92,g=1.15),eye2=dict(b=.16,w=.92,g=1.15),
       m101=dict(b=.09,w=.97,g=1.05,sat=1.0),shoals2=dict(b=.08,w=.72,g=1.0,sat=1.15),dunes=dict(b=.03,w=1.0,g=1.12),waves=dict(b=.34,w=1.0,g=1.05,sat=1.35),arcs=dict(b=.06,w=1.,g=1.05),nile=dict(b=.035,w=.97,g=.95,sat=1.05))
# ---- places. chapter 1: one slow push towards the line; every picture is laid so that its own line lies on the last one
Z1=lambda f:zoom(1.0012**f,640,330)
P1=[(8,'bolt',(2020,1336,.72,0)),(8,'silver',(2833.6,2609.1,.838,147.5)),(136,'valley',(3980.391,913.549,.85,76)),(200,'pine',(1583.829,2806.772,.627,4))]
def m1(k,f): f0,n,(x,y,s,r)=P1[k]; return comp(Z1(f-f0),mat(x,y,s,R(r)))
# ---- chapter 2: through the eye
ZR=1.0036
def m_eye(f): return comp(zoom(ZR**(f-264),540,930),mat(1660,1590,.62,0.,540,940))
def m_eye2(f): return comp(zoom(ZR**(f-328),540,930),mat(1830,1600,.615,0.,540,930))
def m_gal(f): return comp(zoom(ZR**(f-392),540,930),mat(3420,3700,.30,R(-8),540,930))
# ---- chapter 3: one glide over sea floor, sand and cloud, at the speed of the film
SP=.35; VS=np.array([-20.3,-43.5]); V=VS*.75*SP
def glide(M,f,f1): return comp(R180,comp(T2(*(V*(f-f1))),M))
def m_shoal(f): return glide(mat(3122.842,2119.398,.697,R(232)),f,584)
def m_dune(f): return glide(mat(2407.86,1843.791,.85,R(178)),f,648)
def film_wave(f):
    u=196+SP*(f-648); i=int(round(u)); return f'waves:{i}',lambda g:comp(R180,comp(mat(1440,1392,.75),T2(*(VS*(196+SP*(g-648)-i)))))
# ---- the end: galaxies, then the lights of the Nile, film at its own speed
def m_arcs(f):
    a=np.arange(0,f-712+1e-6,.5); w=np.clip(a/64,0,1); w=w*w*(3-2*w); d=((1-w)[:,None]*-V+w[:,None]*np.array([-1.5,4.5])).sum(0)*.5 if f>712 else 0*V; return comp(T2(*d),mat(1950,1990,.79))
def m_nile(f): i=f-740+40; c=np.interp(np.clip(np.arange(i-30,i+31),0,290),[0,134,172,210,248,290],[.50,.50,.55,.61,.655,.66]).mean(); return mat(2400*(1-c),1392,.6905,np.pi,540,960)
def shot(n,fn,f): return pic(n,fn(f),fn(f+.5))
def strike(f):          # a stroke, a second stroke along the same channel, then the glow dying away
    g=lambda f0,a,t:a*np.exp(-(f-f0)/t) if f>=f0 else 0.
    return g(8,1.0,2.2)+g(8,.35,14)+g(14,.75,3.)+g(14,.30,16)
def frame(f):
    if f<136:
        o=0
        e=strike(f)
        if e>.002: o=o+LINT(tone(shot('bolt',lambda g:m1(0,g),f),**G['bolt']))*min(e,1.3)
        q=smooth(18,100,f)**1.7
        if q>.001: o=o+LINT(tone(shot('silver',lambda g:m1(1,g),f),**G['silver']))*q
        o=np.zeros((H,W,3),np.float32) if np.isscalar(o) else o; return srgb(o)
    if f<200: return tone(shot('valley',lambda g:m1(2,g),f),**G['valley'])
    if f<264: return tone(shot('pine',lambda g:m1(3,g),f),**G['pine'])
    if f<328: return tone(shot('eye',m_eye,f),**G['eye'])
    if f<520:
        o=0; e=1-smooth(376,462,f); e=e**2.2
        if f<462: o=o+LINT(tone(shot('eye2',m_eye2,f),**G['eye2']))*e
        q=smooth(388,470,f)**1.6
        if f>388: o=o+LINT(tone(shot('m101',m_gal,f),**G['m101']))*q
        return srgb(o)
    if f<584: return tone(shot('shoals2',m_shoal,f),**G['shoals2'])
    if f<648: return tone(shot('dunes',m_dune,f),**G['dunes'])
    if f<712: n,fn=film_wave(f); return tone(shot(n,fn,f),**G['waves'])
    o=0; e=(1-smooth(734,796,f))**2.0; q=smooth(736,790,f)**1.4
    if f<796: o=o+LINT(tone(shot('arcs',m_arcs,f),**G['arcs']))*e
    if f>=740: o=o+LINT(tone(warp(f'nile:{f-700}',m_nile(f)),**G['nile']))*q
    return srgb(o)*(1-smooth(944,967,f))
def LINT(x): x=np.maximum(x,0); return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype(np.float32)
def final(f): return u8(post(frame(f)*VG,f),f)
