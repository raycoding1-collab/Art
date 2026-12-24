from engine import *
from engine import _c
N=768
reg['sun']=(961,540,449.5)
_ch={28:(494,347),32:(484,351),36:(484,354),40:(478,373),44:(475,386),48:(472,411),52:(468,424),56:(462,424),60:(478,437),64:(484,437),68:(490,437),71:(490,437)}
def chute(k):
    i=int(round(28+k*1.75)); i=min(i,71); c=(float(np.interp(i,list(_ch),[v[0] for v in _ch.values()])),float(np.interp(i,list(_ch),[v[1] for v in _ch.values()])),246.)
    reg['chute']=c; n=f'chute:{i+1}'; _c.pop(n,None); return n
def sun(k): return f'sun:{min(k+1,78)}'

# ---------- ACT IV: nested pull-out. (name, hole radius, hole offset, own mask radius, rotation deg/frame)
LV=[('ecl1',0,(0,0),1.0,0),
    ('drill',.353,(0,0),1.75,.05),('zinnia',.27,(.02,-.01),1.02,.10),('hatch',.725,(.0,.0),1.05,0),('mirror_gold',.70,(-.0,.0),1.05,-.06),
    ('fan_blue',.19,(.045,-.045),1.30,0),('tun1',.625,(.02,.02),1.45,0),('crater2',.97,(0,0),1.25,0),('hur1',.36,(.0,.0),1.44,-.05),
    ('sat_hex',.40,(.0,.0),1.0,.12),('ring',.60,(0,0),1.16,0),('cartwheel',.27,(.0,.165),1.25,.05),('helix_multi',.90,(0,0),9,0)]
LOGZ=[0.]                                     # log-scale of each level relative to level 0
for a,b in zip(LV,LV[1:]): LOGZ.append(LOGZ[-1]+np.log(a[3]/b[1]))
F0,F1=426,768                                 # zoom clock; keeps running through the loop point into frame 0..95
fr=np.arange(F0,F1+96); v=smooth(426,470,fr)*(1-smooth(668,762,fr)*.955)
v=v*(1+.42*np.exp(-((fr)%12)/3.2)*(fr<700));
HERO=np.log(.70)                              # helix scale at the loop point
tot=LOGZ[-1]-HERO; i1=F1-F0; v=v*tot/v[:i1].sum(); G=np.concatenate([[0],np.cumsum(v)])
def gz(f):  # accumulated log zoom at frame f (f may run past 768)
    return np.interp(f,np.arange(F0,F0+len(G)),G)
def nested(f):
    g=gz(f); rate=float(v[min(max(int(f-F0),0),len(v)-1)]); img=None; top=len(LV)-1
    for k in range(len(LV)):                  # innermost layer that already covers the whole frame: nothing outside it shows
        if np.exp(LOGZ[k]-g)*LV[k][3]*.93>2.95: top=k; break
    for k in range(top,-1,-1):                # outermost first
        n,h,o,m,rt=LV[k]; z=np.exp(LOGZ[k]-g); e=m*z
        if e*R<2.5: continue
        if k<len(LV)-1 and f>756: continue    # the pupil is clear again before the loop point
        if k==top: img=blurred(n,z,rate,rt*(f-600),o); continue
        q=int(e*R*1.06)+3; b=(max(int(CX)-q,0),max(int(CY)-q,0),min(int(CX)+q,W),min(int(CY)+q,H)); s=np.s_[b[1]:b[3],b[0]:b[2]]; rh=RHO[s]
        L=blurred(n,z,rate,rt*(f-600),o,b); ft=max(.022,.05*e); a=1-smooth(e-ft,e+ft*.35,rh)
        L=L*(1-.55*smooth(.80*e,e,rh))[...,None]                      # contact shadow at the rim
        img[s]=img[s]*(1-a[...,None])+L*a[...,None]
    if f>706 and top==len(LV)-1:              # everything dissolves into the pupil
        a=smooth(708,756,f); img=img*(1-a)+blurred('helix_multi',np.exp(LOGZ[-1]-g),rate,0,(0,0))*a
    return img
def blurred(n,z,rate,rot,o,box=None):
    s=min(max(int(np.ceil(rate*170)),1),5); ts=np.linspace(-.25,.25,s) if s>1 else [0]
    return sum(layer(n,z*np.exp(-rate*t),rot,off=o,box=box,fast=s>2) for t in ts)/s

def free(n,cx,cy,sc,px,py,rot=0,feather=160):
    """place source point (cx,cy as fractions) at screen (px,py) with absolute scale; edges feather into black"""
    im=cv2.imread(S+f'img/{n}.png') if ('f',n) not in _c else _c[('f',n)]
    _c[('f',n)]=im; h,w=im.shape[:2]; k=1
    M=np.float32([[sc,0,px-sc*cx*w],[0,sc,py-sc*cy*h]]); o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC).astype(np.float32)/255
    t,b=py-sc*cy*h,py+sc*(1-cy)*h; y=yy[:,:1]
    return o*(smooth(t,t+feather,y)*(1-smooth(b-feather,b,y)))[...,None]

# ---------- ACT II: 6-frame then 3-frame cuts, ordered round the colour wheel, then drained to grey
M=[(204,'sunprom'),(210,'sun304'),(216,'zinnia'),(222,'flameball'),(228,'mirror_gold'),(234,'ecl_gold'),
   (240,'engine_yel'),(246,'tun1'),(252,'hatch'),(258,'cupola'),(270,'jup_south'),(276,'water1'),(282,'visor3'),
   (312,'fan_blue'),(315,'visor1'),(318,'cartwheel'),(321,'sn1987a'),(324,'water2'),(327,'soyuz'),(330,'ring'),(333,'galaxy2'),
   (336,'fans6'),(339,'moon'),(342,'sat_hex'),(345,'crater2'),(348,'drill2'),(351,'tun3'),(354,'tun2'),(357,'earth_night'),(360,'trails')]
SPIN={'zinnia':.7,'trails':2.4,'galaxy2':.8,'cartwheel':.8,'jup_south':.5,'sat_hex':.8,'water1':.6,'ring':.4}
Z0={'soyuz':1.,'sn1987a':1.05,'zinnia':1.04,'cupola':1.04,'jup_south':1.07,'trails':1.0}
CUTS=[0,24,36,42,48,72,84,96,120,156,180,192]+[c for c,_ in M if c<288]+[288]+[c for c,_ in M if c>=312]+[384]
def mont(f):
    i=max(k for k,(c,_) in enumerate(M) if c<=f); c,n=M[i]; e=M[i+1][0] if i+1<len(M) else 384; k=f-c; d=e-c
    p=np.exp(-k/2.2); z=Z0.get(n,1.)*(1+.07*p);
    return shot(n,z,rot=SPIN.get(n,0)*(k-d/2),spin=SPIN.get(n,0),blur=-.028*p if d>3 else 0)
def under(f):  # picture just before a cut, used for the 1-frame 'inside first, outside after' ring cut
    return frame_pic(f-1)
def frame_pic(f):
    if f<48:
        z=np.exp(-gz(768+f)+LOGZ[-1]); n='helix_multi' if f<24 else 'helix_hst' if f<36 else 'helix_gold' if f<42 else 'helix_ir'
        k=f-(0 if f<24 else 24 if f<36 else 36 if f<42 else 42); return shot(n,z*(1+(.03*np.exp(-k/2.) if f>=24 else 0)),vg=0)*vign(.8,1.15,2.5,.12)
    if f<72:
        k=f-48; new=shot('retina',1.0+.16*np.exp(-k/5.),rot=-8*np.exp(-k/9.),blur=-.03*np.exp(-k/5.),vg=.6)
        if k<7:
            r=min(.60+.9*(k/6)**1.6*2.2,.985*(1.0+.16*np.exp(-k/5.))); old=frame_pic(47); a=disc(r,.03); return old*(1-a)*(1-k/6.5)+new*a
        return new
    if f<84: k=f-72; return shot('hur1',.92*(1+.10*np.exp(-k/3.))+.004*k,rot=-.5*k,spin=-.5)
    if f<96: k=f-84; return shot('typhoon',1.0*(1+.10*np.exp(-k/3.)),rot=1.0*k,spin=1.0)
    if f<120:
        k=f-96; return free('limb1',.655,.170,1.02+.0050*k,540,700+.8*k)*(.30+.92*float(smooth(-2,20,k)))
    if f<156:
        k=f-120; t=k/35.; t=t*t*(3-2*t); z=np.exp(np.log(7.)*(1-t)); return layer('marble',z,dy=(z-1)*R)*vign(1-.4*(1-t),1.05,2.35,.0)
    if f<180: k=f-156; return earthset(k)
    if f<192: k=f-180; s=.60+.0035*k+.05*np.exp(-k/2.5); return free('limb3',.447,.403,s,CX,CY,feather=220)*vign(.55)
    if f<204: k=f-192; return shot(sun(int(k*2)),1+.09*np.exp(-k/2.4),blur=-.03*np.exp(-k/2.4))*(1-smooth(1.13,1.235,np.abs(xx-CX)/R/(1+.09*np.exp(-k/2.4))))[...,None]
    if 288<=f<312: k=f-288; return shot(chute(k),1.0+.0*k)
    if f<372: return mont(f)
    if f<384:                                  # the circle closes
        k=f-372; r=2.3*(1-ease((k+1)/11.))**1.0; return mont(f)*disc(r,.04)*(1-.3*k/12)
    if f<432:
        k=f-384; e=layer('ecl1',1.0+.075*((42-min(k,42))/42)**2,rot=.03*k); br=min(1,(k+1)/4.)*(1.12+.10*np.sin(k*.31)*np.exp(-k/40.)); e=e*br*(1-.35*(1-smooth(1.0,1.012,RHO)))[...,None]
        return e if f<426 else nest_open(f)
    if f<470: return nest_open(f)
    return nested(f)*vign(.8,1.15,2.5,.12)
def nest_open(f):   # daylight rises on the hole that the eclipse was hiding in
    e=layer('ecl1',np.exp(-gz(f)),rot=.03*(f-384))*1.12; a=smooth(428,452,f); n=nested(f)*vign(.8,1.15,2.5,.12); z=np.exp(-gz(f)); i=(1-smooth(z*.98,z*1.02,RHO))[...,None]
    return np.maximum(e*(1-a*(1-0*i)),n*a) if a<1 else n
ES=json.load(open(S+'earthset.json')) if os.path.exists(S+'earthset.json') else [.474*4500,.7316*3000,763]
def earthset(k):
    z=1.0+.05*np.exp(-k/3.)+.0036*k; s=R/ES[2]*z; return free('earthrise',ES[0]/4500,ES[1]/3000,s,CX,CY,feather=190)*1.15
RING={204,216,222,228,240,246,252,270,276,282}          # inside-first cuts
def captions(img,f):
    T=text
    img=T(img,['The eye is','the first circle;'],f,4,66,step=6,sz=78)
    img=T(img,['the horizon which it forms','is the second;'],f,98,174,step=6,sz=78)
    img=T(img,['and throughout nature'],f,192,234,step=6,sz=78)
    img=T(img,['this primary figure'],f,240,282,step=6,sz=78)
    img=T(img,['is repeated'],f,288,322,step=6,sz=78)
    img=T(img,['without end.'],f,330,364,step=6,sz=78)
    img=T(img,['Around every circle'],f,396,452,step=8,sz=78)
    img=T(img,['another can be drawn;'],f,462,528,step=6,sz=78)
    img=T(img,['there is no end in nature,'],f,552,640,step=6,sz=78)
    img=T(img,['but every end','is a beginning.'],f,680,750,step=8,sz=78)
    img=T(img,['Emerson, Circles, 1841'],f,722,750,step=0,sz=40,y=1584,st='400-italic',fade=12)
    return img
def frame(f):
    p=frame_pic(f)
    if f in RING: a=disc(1.0,.02); p=p*a+under(f)*(1-a)
    return captions(post(p,f).astype(np.float32)/255,f)
def final(f): return (np.clip(frame(f),0,1)*255+.5).astype(np.uint8)
