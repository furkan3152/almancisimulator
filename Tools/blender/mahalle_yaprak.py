"""Sokak yeşili dokusu: erguvan çiçeği, fıstık çamı, sarmaşık, mor salkım. python3 Tools/blender/mahalle_yaprak.py
Çıktı: Assets/Textures/seh/seh_yesil_kes.png + Tools/harita/mahalle_yesil.json (hücre: u0,v0,u1,v1; v aşağıdan)."""
import os, json, math, random, colorsys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); S=1024; Q=3; R=random.Random(34); K={}; A=Image.new('RGBA',(S,S),(0,0,0,0))
def ton(h,s,v): return tuple(int(255*max(0,min(1,c))) for c in colorsys.hsv_to_rgb(h%1,min(1,s),min(1,v)))
def yaprak(d,x,y,r,a,c,dis=.62,kose=0):
    """tek yaprak: iki yarısı farklı ışıkta"""
    ux,uy=math.cos(a),math.sin(a); vx,vy=-uy,ux; P=lambda t,w:(x+ux*r*t+vx*r*w,y+uy*r*t+vy*r*w)
    sol=[P(0,0),P(.25,dis*.8),P(.6,dis*.62),P(1,0)] if not kose else [P(0,0),P(-.12,dis*.75),P(.30,dis*.42),P(.52,dis*.80),P(.66,dis*.30),P(1,0)]; ayna=[P(t,-w) for t,w in ([(0,0),(.25,dis*.8),(.6,dis*.62),(1,0)] if not kose else [(0,0),(-.12,dis*.75),(.30,dis*.42),(.52,dis*.80),(.66,dis*.30),(1,0)])]
    d.polygon(sol,fill=c+(255,)); k=tuple(int(q*.80) for q in c); d.polygon(ayna,fill=k+(255,)); d.line([P(0,0),P(.95,0)],fill=tuple(min(255,int(q*1.18)) for q in c)+(255,),width=max(1,int(r*.05)))
def koy(ad,x,y,w,h,ciz,bos):
    im=Image.new('RGBA',(w*Q,h*Q),(0,0,0,0)); ciz(ImageDraw.Draw(im),w*Q,h*Q); im=im.resize((w,h),Image.LANCZOS); a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; t=a[...,:3]*al
    b=nd.gaussian_filter(t,(7,7,0)); m=nd.gaussian_filter(al,(7,7,0)); dol=np.where(m>.01,b/np.maximum(m,.01),np.array(bos,float)); o=np.where(al>.35,a[...,:3],dol); out=np.concatenate([o,al*255],-1); A.paste(Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA'),(x,y)); K[ad]=[round(v,5) for v in((x+1)/S,1-(y+h-1)/S,(x+w-1)/S,1-(y+1)/S)]
def dal(d,P,w,c=(86,66,54)):
    for a,b in zip(P,P[1:]): d.line([a,b],fill=c+(255,),width=max(2,int(w)))
def erguvan(d,w,h):
    cx=w/2; T=[]
    for i in range(9):                                                        # dallar yelpaze; çiçek doğrudan dalda
        a=math.radians(-90+(i-4)*21+R.uniform(-6,6)); L=h*R.uniform(.70,.93)*(1-.06*abs(i-4)); P=[(cx,h*.97)]
        for k in range(1,7): u=k/6; P.append((cx+math.cos(a)*L*u+R.uniform(-1,1)*w*.012,h*.97+math.sin(a)*L*u+u*u*h*.05)); T.append((*P[-1],u))
        dal(d,P,w*.012)
    N=[]
    for x,y,u in T:
        for _ in range(46): r=abs(R.gauss(0,.052))*w*(.6+u*.7); b=R.uniform(0,2*math.pi); N.append((x+r*math.cos(b),y+r*math.sin(b)*.8,u))
    R.shuffle(N)
    for i,(x,y,u) in enumerate(N):
        if not(w*.03<x<w*.97 and h*.03<y<h*.97): continue
        q=i/len(N); r=w*R.uniform(.011,.017); c=ton(R.uniform(.865,.915),R.uniform(.46,.66)-.12*q,.50+.42*q+R.uniform(-.06,.06)); d.ellipse((x-r,y-r*.8,x+r,y+r*.8),fill=c+(255,)); r*=.5; d.ellipse((x-r,y-r*1.5,x+r*.6,y),fill=ton(.89,.34,min(1,.62+.40*q))+(255,))
    for _ in range(16): x,y,u=R.choice(T); yaprak(d,x,y,w*.045,R.uniform(0,6.3),ton(.25,.55,R.uniform(.45,.62)),.8)
def cam(d,w,h):
    """ibre kümeleri: yukarı kavisli fırçalar"""
    N=[]
    for i in range(70): t=R.random(); x=w*(.09+.82*t); ust=h*(.10+.34*abs(2*t-1)**2.2); N.append((x,R.uniform(ust+h*.10,h*(.90-.14*abs(2*t-1)))))
    N.sort(key=lambda p:-p[1]); dal(d,[(w*.5,h*.98),(w*.30,h*.70),(w*.12,h*.55)],w*.013); dal(d,[(w*.5,h*.98),(w*.52,h*.60),(w*.55,h*.35)],w*.014); dal(d,[(w*.5,h*.98),(w*.72,h*.68),(w*.90,h*.55)],w*.013)
    for i,(x,y) in enumerate(N):
        q=1-y/h
        for k in range(40): a=math.radians(R.uniform(-172,-8)); L=w*R.uniform(.045,.085); c=ton(R.uniform(.235,.30),R.uniform(.48,.66),.24+.44*q+R.uniform(-.06,.10)*(1.5 if a<0 else 1)); d.line([(x,y),(x+math.cos(a)*L,y+math.sin(a)*L)],fill=c+(255,),width=int(w*.0050))
def sarmasik(d,w,h,cicek=False):
    """duvar sarmaşığı: altta sık, yukarı parmak parmak"""
    N=[]; kol=[(R.uniform(.06,.94),R.uniform(.45,.97),R.uniform(.05,.12)) for _ in range(13)]
    for _ in range(5200):
        x,y=R.random(),R.random(); ic=any(abs(x-a-.03*math.sin(y*9+a*20))<g*(1.15-y/b*.8) and y<b for a,b,g in kol)
        if ic and .02<x<.98 and .03<y<.97: N.append((x*w,h*(1-y)))
    for a,b,g in kol: dal(d,[((a+.03*math.sin(t*b*9+a*20))*w,h*(1-t*b)) for t in np.linspace(0,1,14)],w*.006,(74,60,46))
    N=N[:2100]; R.shuffle(N)
    for i,(x,y) in enumerate(N): q=i/len(N); yaprak(d,x,y,w*R.uniform(.026,.042),math.radians(R.uniform(30,150)),ton(R.uniform(.24,.33),R.uniform(.52,.72),.20+.36*q+R.uniform(-.05,.07)),.62,1)
def salkim(d,w,h):
    """mor salkım: üstte yaprak, aşağı sarkan salkımlar"""
    dal(d,[(w*u,h*(.10+.02*math.sin(u*9))) for u in np.linspace(0,1,12)],h*.020,(92,76,62))
    for i in range(260): yaprak(d,R.uniform(.02,.98)*w,h*R.uniform(.05,.27),w*R.uniform(.020,.034),math.radians(R.uniform(20,160)),ton(R.uniform(.24,.29),.60,R.uniform(.34,.62)),.42)
    for i in range(24):
        x=w*(.03+.94*(i+.5)/24)+R.uniform(-1,1)*w*.012; L=h*R.uniform(.34,.66); y0=h*R.uniform(.15,.27)
        for k in range(150): u=R.random()**.8; r=w*.026*(1-u)**.7+w*.003; b=k/150; X,Y=x+R.uniform(-r,r),y0+L*u; e=w*R.uniform(.0050,.0075); d.ellipse((X-e,Y-e,X+e,Y+e*1.2),fill=ton(R.uniform(.735,.775),R.uniform(.30,.50)-.1*b,.56+.38*b)+(255,))
def ot(d,w,h,cicek=0):
    """biçilmemiş ot öbeği; cicek: papatya ve gelincik"""
    N=[(R.gauss(.5,.17),R.uniform(.35,1.)) for _ in range(150)]; N.sort(key=lambda n:-n[1])
    for i,(x,b) in enumerate(N):
        q=i/len(N); b*=1-1.1*abs(x-.5); x0=x*w; e=(x-.5)*w*.55+R.uniform(-.09,.09)*w; k=w*.010; P=[(x0+e*t*t,h*(1-.93*b*t)) for t in(0,.35,.7,1)]; d.polygon([(P[0][0]-k,P[0][1]),(P[1][0]-k,P[1][1]),(P[2][0]-k*.6,P[2][1]),P[3],(P[2][0]+k*.6,P[2][1]),(P[1][0]+k,P[1][1]),(P[0][0]+k,P[0][1])],fill=ton(R.uniform(.17,.25),R.uniform(.38,.54),.46+.30*q+R.uniform(-.05,.07))+(255,))
    for i in range(cicek):
        x,y_=w*R.uniform(.16,.84),h*R.uniform(.12,.5); r=w*.030; c=(238,236,224) if i%3 else (206,52,36); [d.ellipse((x+r*.8*math.cos(a)-r*.6,y_+r*.6*math.sin(a)-r*.5,x+r*.8*math.cos(a)+r*.6,y_+r*.6*math.sin(a)+r*.5),fill=c+(255,)) for a in np.arange(0,6.28,.9)]; d.ellipse((x-r*.5,y_-r*.4,x+r*.5,y_+r*.4),fill=((232,184,44) if i%3 else (40,28,26))+(255,))
if __name__=='__main__':
    koy('erg1',4,4,330,286,erguvan,(190,90,140)); koy('erg2',344,4,330,286,erguvan,(190,90,140)); koy('cam1',4,298,330,230,cam,(60,84,40)); koy('cam2',344,298,330,230,cam,(60,84,40)); koy('salkim',684,4,336,336,salkim,(120,110,150)); koy('sarmasik1',4,536,480,480,sarmasik,(52,74,34)); koy('sarmasik2',494,536,480,480,sarmasik,(52,74,34)); koy('ot1',684,352,162,120,ot,(122,138,76)); koy('ot2',854,352,162,120,lambda d,w,h:ot(d,w,h,15),(122,138,76))
    A.save(KOK+'/Assets/Textures/seh/seh_yesil_kes.png',optimize=True); json.dump(K,open(KOK+'/Tools/harita/mahalle_yesil.json','w')); print(K); b=Image.new('RGB',(S,S),(150,160,175)); b.paste(A,mask=A.split()[3]); b.resize((800,800)).save('/root/almanci_kaynak/oniz/duz_yesil.jpg')
