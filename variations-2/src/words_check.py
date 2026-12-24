"""contrast of the words against the picture right behind and around them (WCAG formula; at least 3:1 wanted for large letters)"""
import numpy as np,cv2,film as m
for k,(a,b,*_) in enumerate(m.WORDS):
    R=[]
    for f in np.linspace(a+42,b-34,4).astype(int):
        i=next(i for i in range(len(m.SHOTS)) if m.span(i)[0]<=f<m.span(i)[1]); x=m.look(next(m.frames(i,int(f)-m.span(i)[0],1)),**m.SHOTS[i][6])*m.fade(f)**2.2; mk,g=m.ink(k); z=cv2.dilate((mk>.5).astype(np.uint8),np.ones((13,13)))>0; bg=x*(1-.75*np.clip(g*1.7,0,1))[...,None]; T=.0722*.77+.7152*.83+.2126*.86; l=(bg@m.L)[z]; R+=[(T+.05)/(np.percentile(l,q)+.05) for q in (50,99)]
    print(m.WORDS[k][5][0],'| usual %.1f:1, worst %.1f:1'%(min(R[::2]),min(R[1::2])))
