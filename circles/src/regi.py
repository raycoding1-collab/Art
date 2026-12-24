import os
# name: (cx/w, cy/h, r/w, refine, crop(x0,y0,x1,y1 fractions) or None)
REG={
'helix_multi':(.402,.495,.178,0,None),'helix_gold':(.418,.462,.190,0,None),'helix_ir':(.500,.495,.130,0,None),'helix_hst':(.520,.498,.132,0,None),
'retina':(.5,.5,.498,0,None),'hur1':(.517,.560,.200,0,None),'typhoon':(.483,.387,.360,0,None),
'jup_south':(.5,.51,.531,1,None),'sdo171':(.5,.5,.389,1,(0,0,1,.955)),'sun304':(.5,.5,.394,1,(0,0,1,.955)),'sunprom':(.585,.495,.366,1,None),
'ecl1':(.519,.486,.1275,1,None),'ecl_gold':(.4745,.51,.279,1,None),'moon':(.485,.498,.121,1,None),'ring':(.498,.472,.245,0,None),
'sn1987a':(.472,.508,.290,0,None),'cartwheel':(.615,.419,.240,0,None),'galaxy2':(.5,.5,.230,0,None),'crater1':(.51,.504,.510,0,None),'crater2':(.555,.479,.350,1,None),
'zinnia':(.468,.476,.266,0,None),'fan_red':(.530,.295,.436,0,None),'fan_blue':(.425,.604,.230,0,(0,.168,1,.83)),'fans6':(.504,.663,.117,1,None),'engine_yel':(.785,.54,.175,0,None),
'mirror_gold':(.445,.404,.232,0,None),'visor1':(.432,.517,.219,0,None),'visor2':(.355,.375,.334,0,None),'visor3':(.451,.486,.305,0,None),
'cupola':(.527,.489,.198,1,None),'soyuz':(.5,.345,.48,0,None),'hatch':(.5,.476,.228,1,None),'flameball':(.53,.482,.313,1,None),'water1':(.438,.487,.291,1,None),'water2':(.5255,.519,.215,1,None),
'trails':(.415,.342,.200,0,None),'eddy':(.504,.495,.234,0,None),'sat_hex':(.501,.5,.461,1,None),'drill':(.519,.5145,.150,0,None),'drill2':(.449,.405,.166,0,None),
'tun1':(.532,.738,.186,0,(.13,.055,.868,.945)),'tun2':(.51,.36,.170,0,(.055,.13,.945,.87)),'tun3':(.508,.494,.190,0,(.13,.055,.868,.945)),
'marble':(.502,.4915,.417,1,None),'earth_night':(.5,.5,.236,1,None)}
import cv2,numpy as np
W,H=1080,1920; CX,CY,R=540,880,420
def refine(g,x,y,r):
    # maximise |radial gradient| averaged over the circle, robust to partial occlusion
    g=cv2.GaussianBlur(g,(0,0),max(1,r*.006)).astype(np.float32); t=np.linspace(0,2*np.pi,240,endpoint=False); c,s=np.cos(t),np.sin(t)
    def sc(x,y,r):
        d=r*.02; a=cv2.remap(g,((x+(r-d)*c)[None]).astype(np.float32),((y+(r-d)*s)[None]).astype(np.float32),1); b=cv2.remap(g,((x+(r+d)*c)[None]).astype(np.float32),((y+(r+d)*s)[None]).astype(np.float32),1)
        return np.mean(np.minimum(np.abs(a-b),60))
    p=(x,y,r); best=sc(*p)
    for st in (.03,.015,.008,.004,.002):
        k=True;n=0
        while k and n<12:
            k=False;n+=1
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    for dr in (-1,0,1):
                        q=(p[0]+dx*st*r,p[1]+dy*st*r,p[2]+dr*st*r)
                        if abs(q[0]-x)<.12*r and abs(q[1]-y)<.12*r and abs(q[2]-r)<.12*r:
                            v=sc(*q)
                            if v>best+1e-6: best=v;bp=q;k=True
            if k:p=bp
    return p
def solve(n):
    cx,cy,r,ref,crop=REG[n]; im=cv2.imread(os.path.dirname(os.path.abspath(__file__))+f'/img/{n}.png'); h,w=im.shape[:2]; x,y,rr=cx*w,cy*h,r*w
    if ref: x,y,rr=refine(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),x,y,rr)
    return n,(float(x),float(y),float(rr))
