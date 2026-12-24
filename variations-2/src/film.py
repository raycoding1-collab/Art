"""The film as a list of shots. Cuts fall on the swells of the music: one every 4.3636 s (55 beats a minute, 4 beats)."""
import json,os,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H,FPS=1920,960,24; MUSIC=3.0; T0,BAR=10.88,240/55
F=lambda k:round((MUSIC+T0+BAR*k)*FPS)
END=F(40)+10*FPS                                                  # the last picture is gone here
# name, clip, first second, from swell, to swell, (left,top,width) of the 2:1 frame after turning, look
SHOTS=[
 ('ember',    'ctenophore',   5.4, None,0,(0,60,1920), dict(b=.012,ex=1.25,teal=.35,sat=1.0)),
 ('fireworks','iridogorgia', 77.2, 0,2,(0,0,1920),    dict(b=.004,ex=1.15,sat=.9,step=2)),
 ('colony',   'siphonophore',13.45, 2,4,(0,60,1920),   dict(b=.012,ex=1.35,teal=.42,sat=.85)),
 ('bell',     'poralia',     26.15, 4,6,(0,40,1920),   dict(b=.010,ex=1.15,teal=.42,sat=.9)),
 ('whips',    'relicanthus', 57.2, 6,8,(0,60,1920),   dict(b=.004,ex=1.1,sat=.95)),
 ('sea',      'cloudsea',     0.0, 8,9.5,(0,120,3840), dict(b=.010,ex=.85,sat=1.1,cool=.06,con=1.3)),
 ('arms',     'octopus',     36.6, 9.5,11,(0,100,1920),dict(b=.02,ex=.42,sat=1.0,cool=.26,con=1.45)),
 ('cyclone',  'cyclone',     14.35, 11,13,(330,40,3760),dict(b=.02,ex=.62,sat=.9,con=1.3)),
 ('coral',    'canyons',    107.35,13,14,(0,60,1920), dict(b=.008,ex=.95,sat=.95)),
 ('coast',    'coast',       14.0, 14,16,(200,390,3800),dict(b=.004,ex=1.25,sat=.9)),
 ('lantern',  'sponge',     120.6, 16,17,(0,60,1920), dict(b=.006,ex=1.0,sat=.9)),
 ('nile',     'nile',         9.9, 17,19,(1060,680,2940),dict(b=.004,ex=1.25,sat=.9)),
 ('star',     'brisingid',  105.8, 19,21,(0,20,1920), dict(b=.02,ex=.55,sat=.85,cool=.22,con=1.35)),
 ('cells',    'cells',        9.65, 21,23,(100,60,3900),dict(b=.02,ex=.62,sat=.9,con=1.3)),
 ('ripples',  'ripples',     14.0, 23,24,(0,120,1920),dict(b=.015,ex=.6,sat=.8,con=1.25)),
 ('aurora',   'aurora',       8.4, 24,26,(0,330,3640),dict(b=.004,ex=1.2,sat=.9)),
 ('squid',    'squid',       33.6, 26,27,(0,60,1920), dict(b=.03,ex=.8,teal=.25,sat=.85,con=1.25)),
 ('ember2',   'trachymedusa', 5.0, 27,28,(0,120,1920),dict(cover=7,b=.05,ex=.8,sat=.95,con=1.25)),
 ('river',    'aurora2',     12.5, 28,29.5,(0,860,2600),dict(b=.01,ex=.62,sat=1.0,con=1.3)),
 ('fire',     'relicanthus', 78.0, 29.5,31,(0,60,1920), dict(b=.004,ex=1.05,sat=.95)),
 ('sun',      'sunset',       3.0, 31,33,(0,180,3840),dict(b=.0,ex=.85,sat=.9)),
 ('red',      'redstar',    149.3, 33,34,(0,60,1920), dict(b=.01,ex=.95,sat=.95)),
 ('gold',     'featherstar', 92.6, 34,35,(0,60,1920), dict(b=.01,ex=.9,sat=.85)),
 ('stars',    'stars',        1.40,35,36,(300,0,3400), dict(b=.03,ex=1.35,sat=1.1)),
 ('glass',    'lobate',      14.6, 36,37,(0,30,1920), dict(b=.072,ex=1.6,teal=.38,sat=.85)),
 ('galaxy',   'milkyway',     2.7, 37,40,(0,120,3840),dict(b=.03,ex=1.3,sat=1.1)),
 ('last',     'trachymedusa',20.72, 40,None,(0,60,1920),dict(b=.03,ex=1.05,teal=.2,sat=.95)),
]
SRC=json.load(open(P+'/src/sources.json'))['clips']
def span(i):
    n,c,t,a,b,box,g=SHOTS[i]; return (0 if a is None else F(a)),(END if b is None else F(b))
def frames(i,first=0,count=None,every=1):
    """the shot's own frames in order (16 bit, cropped to 2:1, reduced to 1920x960, never enlarged)"""
    n,c,t,a,b,(x,y,w),g=SHOTS[i]; s=SRC[c]; N=span(i)[1]-span(i)[0]; count=count or N; st=g.get('step',1); assert w>=W; f=f"{P}/clips/{s['file']}"; r=s['fps']
    v=['bwdif=mode=send_frame:parity=tff:deint=all'] if s.get('interlaced') else []                   # some deep-sea cameras record interlaced pictures
    v.append('setpts=N/24/TB')
    n0=round((t+first*st/r)*r); ss=t+first*st/r
    if s.get('repeats'):                                          # NASA's orbit clips hold repeated pictures in a fixed rhythm; leave them out, so that the movement is even
        q,z=s['repeats']; n0=round(t*r+first*q/(q-len(z))); ss=(n0-.5)/r; v.append("select='not("+'+'.join(f'eq(mod(n+{n0},{q}),{a})' for a in z)+")'"); v.append('setpts=N/24/TB')
    if st>1: v.append(f"select='not(mod(n,{st}))'")
    v.append('format=yuv444p16'); 
    if s.get('turn'): v.append('hflip,vflip')                      # turned half round (both together are a rotation, not a mirror image)
    v.append(f'crop={w}:{w//2}:{x}:{y}:exact=1'); 
    if s.get('clean'): v.append('hqdn3d=1.6:1.2:3.5:2.5,deband=1thr=0.012:2thr=0.012:3thr=0.012:range=20:blur=1')   # soften the block pattern of the web copies
    elif s.get('noisy'): v.append('hqdn3d=1:1:3:3')
    v.append(f'scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb48le')
    if every>1: v.append(f"select='not(mod(n,{every}))'")
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{ss:.4f}','-i',f,'-an','-vf',','.join(v),'-fps_mode','passthrough','-frames:v',str((count+every-1)//every),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    k=0
    while True:
        d=p.stdout.read(W*H*6)
        if len(d)<W*H*6: break
        yield np.frombuffer(d,np.uint16).reshape(H,W,3); k+=1
    p.wait()
LIN=((np.arange(65536)/65535)**2.4).astype(np.float32); ENC=((np.arange(65536)/65535)**(1/2.4)).astype(np.float32)
L=np.array([.2126,.7152,.0722],np.float32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.20*np.clip(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.72))**2,0,1.6)**1.4)[...,None]
def look(x,b=0,ex=1,sat=1,teal=0,cool=0,step=1,cover=0,con=1.0):
    """one common look: true blacks, a soft shoulder, calm colour; `teal` turns the electric blue of the diving lights towards the colour of deep water"""
    if cover: x=x.copy(); x[:cover]=x[cover+1:2*cover+1]                       # the lower edge of a caption in the source, plain water over it
    x=LIN[x]; x=np.maximum(x-b**1.2*.35,0)*ex
    if teal: x=np.stack([x[...,0]+.02*teal*x[...,2],x[...,1]+.28*teal*x[...,2],x[...,2]*(1-.55*teal)],-1)
    if con!=1: l=np.maximum(x@L,1e-5)[...,None]; x=x*np.minimum((l/.16)**(con-1),3)                          # contrast around middle grey, colours keep their hue
    if cool: x=x*np.array([1-cool,1,1+cool*.9],np.float32)
    l=(x@L)[...,None]; x=np.maximum(l+(x-l)*sat,0); hi=np.maximum(x-.45,0)[::4,::4]                      # light spilling around the brightest parts, slightly warm, as on film
    s=cv2.GaussianBlur(hi,(0,0),3.5)*.10+cv2.GaussianBlur(hi,(0,0),16)*.10; x=x+cv2.resize(s,(W,H),interpolation=cv2.INTER_LINEAR)*np.array([1.15,.95,.8],np.float32); x=x*VG
    k=.55; q=x>k; x[q]=k+(1-k)*(1-np.exp(-(x[q]-k)/(1-k))); return x                                          # soft shoulder
def grain(f): r=np.random.default_rng(7919*f+11); g=cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),.75)*1.9; return g
def out(x,f,fade=1.0):
    x=x*fade**2.2 if fade<1 else x; y=ENC[(np.clip(x,0,1)*65535+.5).astype(np.uint16)]; l=(y@L)[...,None]; y=y+grain(f)[...,None]*(.0045+.016*np.sqrt(np.clip(l,0,1))*(1-l*.7)); r=np.random.default_rng(f).random((H,W,1),np.float32)
    return np.clip(np.floor(np.clip(y,0,1)*255+r),0,255).astype(np.uint8)
def fade(f):
    a=np.clip((f-24)/130,0,1); z=np.clip((END-f)/96,0,1); return float((a*a*(3-2*a))*(z*z*(3-2*z)))

# words: (first frame, last frame, x of the middle, y of the first line, size, lines)
CR=END+14*FPS                                                     # credits until here
WORDS=[(168,316,470,430,112,['Variations']),
 (F(4)+34,F(6)-26,1440,250,56,['Nature is an endless','combination and repetition','of a very few laws.']),
 (F(14)+30,F(16)-26,960,150,54,['She hums the old well-known air through innumerable variations.']),
 (F(40)+34,END-52,560,360,56,['She delights in startling us','with resemblances in the','most unexpected quarters.'])]
CREDITS=[('Words','Ralph Waldo Emerson, “History”, 1841'),('Music','“History” by Johan B. Monell (www.johanmonell.com)'),('Deep sea','NOAA Ocean Exploration'),('Earth from orbit','NASA, International Space Station'),
 ('Skies','ESO/F. Char'),('','ESO/L. Calçada'),('','ESO/B. Tafreshi (twanight.org)'),('','ESO/C. Malin (christophmalin.com)'),('Whales','National Park Service, Glacier Bay / C. Gabriele')]
SMALL='ESO footage and music: Creative Commons Attribution 4.0. Shortened, cropped and colour-graded.'
from PIL import Image,ImageDraw,ImageFont
_c={}
def font(z,w=400): return ImageFont.truetype(P+f'/src/fonts/eb-garamond-latin-{w}-normal.ttf',z)
def ink(key):
    if key not in _c:
        m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
        if key=='credits':
            y=160
            for a,b in CREDITS: d.text((700,y),a,font=font(42),fill=170,anchor='rs'); d.text((740,y),b,font=font(42,500),fill=240,anchor='ls'); y+=60
            d.text((W//2,H-130),SMALL,font=font(34),fill=170,anchor='ms')
        else:
            _,_,x,y,z,L=WORDS[key]
            for k,l in enumerate(L):
                sp=z*.045 if z>100 else z*.012; w=font(z,500).getlength(l)+sp*(len(l)-1); q=x-w/2
                for j,c in enumerate(l): d.text((q,y+k*z*1.28+z*.8),c,font=font(z,500),fill=255,anchor='ls'); q=x-w/2+font(z,500).getlength(l[:j+2])-font(z,500).getlength(l[j+1:j+2])+sp*(j+1)
        a=np.asarray(m,np.float32)/255; _c[key]=(a,cv2.GaussianBlur(a,(0,0),26))
    return _c[key]
def words(x,f):
    """words are light added to the finished picture; the picture behind is held back a little so that they stay easy to read"""
    for k,(a,b,*_) in enumerate(WORDS):
        if a<=f<b:
            e=min((f-a)/40,(b-f)/32,1); e=e*e*(3-2*e); m,g=ink(k); x=x*(1-.75*e*np.clip(g*1.7,0,1))[...,None]; x=x+(np.array([.86,.83,.77],np.float32)-x)*(m*e)[...,None]
    if END<=f<CR:
        e=float(np.clip(min((f-END-8)/40,(CR-10-f)/40),0,1)); e=e*e*(3-2*e); x=x+np.array([.86,.83,.77],np.float32)*(ink('credits')[0]**2.0*e)[...,None]
    return x
