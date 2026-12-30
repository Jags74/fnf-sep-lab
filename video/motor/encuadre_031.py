# Rutas de la sesión del 031: ajustarlas. Uso: python3 encuadre_031.py [toma1,toma2]
"""Reencuadre del 031: seguimiento del atleta, terceros desenfocados y, en pista, fachada sin color ni detalle."""
import sys, json, subprocess, glob, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
from ultralytics import YOLO
G=("eq=contrast=1.07:saturation=0.86:gamma=0.97,huesaturation=saturation=-0.25:colors=g,"
   "colorbalance=rs=0.02:bs=-0.03:rm=0.03:bm=-0.03:rh=0.04:gh=0.01:bh=-0.04,curves=master='0/0.02 0.5/0.47 1/0.96'")
Q=.69746; H=Q/2
SEG=YOLO('models/yolov8s-seg.pt'); POSE=YOLO('models/yolov8s-pose.pt')
WIN=(1080,796); FUL=(1080,1920)
S=lambda clip,t,beats,size=WIN,**p: dict(clip=clip,t=t,d=beats*Q+.12,size=size,p=p)
SHOTS={
 'i1':S('117373',4.75,2,FUL,z=1.75,ay=.47),'i2':S('117370',9.65,2,FUL,z=1.7,ay=.48),'i3':S('117367',11.9,1.5,FUL,fixed=[437,0,720]),
 'i4':S('117301',5.55,1.5,FUL,z=1.7,ay=.47,fach=1),'i5':S('117358',1.45,1,FUL,z=1.6,ay=.47),
 'a1':S('117358',.95,2,z=.95,top=.07,noth=1),'a2':S('117301',4.85,2,z=.98,ay=.38,fach=1),'a3':S('117300',3.75,2,z=1.05,ay=.36,fach=1),
 'b1':S('117362',2.85,2,z=1.0,ay=.40,noth=1),'b2':S('117374',2.45,2,z=1.0,top=.05,noth=1),
 'r1':S('117370',.5,2,z=.72,ay=.36),'r2':S('117370',7.95,2,z=1.05,ay=.46),'r3':S('117370',11.74,2,z=1.05,ay=.46,fach=1),'r4':S('117357',2.12,2,fixed=[0,345,530],fach=1,multi=1),
 'c1':S('117356',2.05,2,z=1.0,ay=.40),'c2':S('117373',4.6,2,z=.95,top=.05),'c3':S('117372',3.95,2,z=.95,top=.03),'c4':S('117359',1.65,2,z=.95,top=.05),
 'c5':S('117408',.95,1,z=.72,ay=.32),'c6':S('117408',7.95,3,z=1.0,ay=.40),
 'o1':S('117409',0,2,z=.85,ay=.36),'o2':S('117409',6.65,3,z=1.05,ay=.40),'o3':S('117409',9.05,3,z=1.0,ay=.42)}
LUD={('117362',2.85):(498,322,578,356),('117356',2.05):(458,318,554,352),('117408',1.2):(565,428,632,458),('117408',7.95):(510,455,580,478),('117373',4.75):(655,270,718,300),('117409',6.65):(610,500,690,528)}
class Rot:
    def __init__(s,clip,t):
        k=[x for x in LUD if x[0]==clip]; s.k=min(k,key=lambda x:abs(x[1]-t)) if k else None
        if s.k:
            x0,y0,x1,y1=LUD[s.k]; g=cv2.cvtColor(frames(clip,s.k[1],.1)[0],cv2.COLOR_BGR2GRAY); s.T=g[y0:y1,x0:x1]; s.pos=None; s.n=0
    def mask(s,fr):
        if not s.k: return None
        g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY); h,w=s.T.shape; r=cv2.matchTemplate(g,s.T,cv2.TM_CCOEFF_NORMED); r[int(.55*g.shape[0]):]=-1
        if s.pos is not None: q=r.copy(); r[:]=-1; a,b=max(0,s.pos[1]-45),max(0,s.pos[0]-45); r[a:s.pos[1]+45,b:s.pos[0]+45]=q[a:s.pos[1]+45,b:s.pos[0]+45]
        _,v,_,l=cv2.minMaxLoc(r); 
        if v>.6: s.pos=l; s.n+=1
        else: return None
        m=np.zeros(g.shape,np.uint8); x,y=s.pos; m[max(0,y-6):y+h+6,max(0,x-10):x+w+12]=255; return m
def cesped(fr,ath):
    H_=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV); m=((H_[...,0]>28)&(H_[...,0]<80)&(H_[...,1]>45)).astype(np.uint8)*255
    h,w=m.shape; m[:int(.45*h)]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); ok=[i for i in range(1,n) if st[i,1]+st[i,3]>=h-4 and st[i,4]>.02*h*w]
    return np.isin(lab,ok).astype(np.uint8)*255
def frames(clip,t,d):
    f=glob.glob(f'/mnt/user-data/uploads/*-{clip}.mp4')[0]
    im=cv2.VideoCapture(f); ok,x=im.read(); h,w=x.shape[:2]
    if w<h: h=round(h*720/w/2)*2; w=720
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f,'-t',f'{d:.3f}','-vf',f'fps=30,scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    n=len(raw)//(w*h*3); return np.frombuffer(raw[:n*w*h*3],np.uint8).reshape(n,h,w,3)
def run(name):
    s=SHOTS[name]; p=s['p']; F=frames(s['clip'],s['t'],s['d']); n,h,w=F.shape[:3]
    det=[]; prev=None
    for fr in F:
        r=SEG(fr,classes=[0],conf=.2,imgsz=960,verbose=False,retina_masks=True)[0]
        B=r.boxes.xyxy.cpu().numpy() if len(r.boxes) else np.zeros((0,4)); M=r.masks.data.cpu().numpy() if r.masks is not None else []
        if len(B):
            A=(B[:,2]-B[:,0])*(B[:,3]-B[:,1])
            if prev is not None:
                c=np.stack([(B[:,0]+B[:,2])/2,(B[:,1]+B[:,3])/2],1); q=np.array([(prev[0]+prev[2])/2,(prev[1]+prev[3])/2]); A=A/(1+((c-q)**2).sum(1)/2e4)
            j=int(np.argmax(A)); prev=B[j]
        else: j=None
        det.append((B,M,j))
    idx=[i for i,x in enumerate(det) if x[2] is not None]; box=np.array([det[i][0][det[i][2]] for i in idx]) if idx else None
    W,Hh=s['size']; asp=W/Hh
    if 'fixed' in p:
        x,y,ch=p['fixed']; ch=float(ch); X=np.full(n,float(x)); Y=np.full(n,float(y)); 
    else:
        T=np.arange(n); b=np.stack([np.interp(T,idx,box[:,k]) for k in range(4)],1); bh=np.percentile(b[:,3]-b[:,1],85)
        ch=min(bh*p['z'],h,w/asp); sm=9
        feet=gaussian_filter1d(b[:,3],sm,mode='nearest'); cx=gaussian_filter1d((b[:,0]+b[:,2])/2,sm,mode='nearest')
        cy=feet-bh*(1-p['ay']) if 'top' not in p else feet-bh-p['top']*ch+ch/2; X=cx-ch*asp/2; Y=cy-ch/2
    cw=ch*asp; X=np.clip(X,0,w-cw); Y=np.clip(Y,0,h-ch)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{Hh}','-r','30','-i','-','-vf',f'{G},format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-g','10',f'tc/{name}.mp4'],stdin=subprocess.PIPE)
    pa=None; wy=None; nb=0; RT=Rot(s['clip'],s['t'])
    for i,fr in enumerate(F):
        B,M,j=det[i]; im=fr
        extra=[]
        if p.get('multi'):
            for z in (640,1280):
                q=SEG(fr,classes=[0],conf=.25,imgsz=z,verbose=False,retina_masks=True)[0]
                if q.masks is not None: extra+=[(m>.5).astype(np.uint8)*255 for m,b in zip(q.masks.data.cpu().numpy(),q.boxes.xyxy.cpu().numpy()) if (b[3]-b[1])>.2*h]
        ath=np.zeros((h,w),np.uint8); oth=np.zeros((h,w),np.uint8)
        for k,m in enumerate(M):
            m=(m>.5).astype(np.uint8)*255; big=p.get('multi') and (B[k][3]-B[k][1])>.2*h
            if k==j or big: ath|=m
            elif not ((min(B[k][2],B[j][2])-max(B[k][0],B[j][0]))>0 and (min(B[k][3],B[j][3])-max(B[k][1],B[j][1]))>.6*(B[k][3]-B[k][1]) and (B[k][3]-B[k][1])>.6*(B[j][3]-B[j][1])): oth|=m
        for m in extra: ath|=m
        if extra: oth&=~ath
        small=cv2.resize(fr,(w//4,h//4),interpolation=cv2.INTER_AREA)
        if p.get('fach'):
            pm=cv2.GaussianBlur(cv2.dilate(ath,np.ones((3,3),np.uint8)),(0,0),1.6).astype(np.float32)[...,None]/255
            hs=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV); borde=(ath>0)&(cv2.erode(ath,np.ones((29,29),np.uint8))==0)
            malo=borde&(((hs[...,0]>21)&(hs[...,0]<102)&(hs[...,1]>105))|((hs[...,0]>=102)&(hs[...,0]<130)&(hs[...,1]>150)))
            mk=cv2.GaussianBlur(cv2.dilate(malo.astype(np.uint8)*255,np.ones((3,3),np.uint8)),(0,0),1.5).astype(np.float32)[...,None]/255
            fr=(fr*(1-mk)+cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)[...,None]*mk*.85).astype(np.uint8)
            gm=cesped(F[i],ath); gm=cv2.GaussianBlur(cv2.erode(gm,np.ones((5,5),np.uint8)),(0,0),3).astype(np.float32)[...,None]/255
            gr=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32); gr=95+(gr-95)*.55
            wa=(1-cv2.dilate(ath,np.ones((3,3),np.uint8)).astype(np.float32)/255); num=cv2.GaussianBlur(gr[...,0]*wa,(0,0),7); den=cv2.GaussianBlur(wa,(0,0),7)+1e-3; bl=(num/den)[...,None]
            band=np.zeros((h,w),np.float32)
            if s['clip'] in('117300','117301'):
                r=POSE(fr,conf=.2,imgsz=960,verbose=False)[0]
                if r.keypoints is not None and len(r.keypoints.xy):
                    kk=int(np.argmax((r.boxes.xywh[:,2]*r.boxes.xywh[:,3]).cpu().numpy())); K=r.keypoints.xy[kk].cpu().numpy()[9:11]; K=K[K[:,1]>0]
                    if len(K)==2:
                        l,rr=sorted(K.tolist()); sl=np.clip((rr[1]-l[1])/max(20,rr[0]-l[0]),-.5,.5); v=np.array([l[0],l[1],sl]); wy=v if wy is None else .3*wy+.7*v
                if wy is not None:
                    c0=(0,int(wy[1]-wy[0]*wy[2])); c1=(w,int(wy[1]+(w-wy[0])*wy[2])); cv2.line(band,c0,c1,1.,120); band=cv2.GaussianBlur(band,(0,0),22)
            band=band[...,None]; bk=bl*(1-band)+gr*band; bk=np.repeat(bk,3,2)*np.float32([.97,1.,1.02])
            bk=bk*(1-gm)+fr*gm; im=(fr*pm+bk*(1-pm)).clip(0,255).astype(np.uint8)
        if oth.any() and not p.get('noth'):
            nb+=1; o=cv2.dilate(oth,np.ones((11,11),np.uint8))&~cv2.dilate(ath,np.ones((5,5),np.uint8)); o=cv2.GaussianBlur(o,(0,0),4).astype(np.float32)[...,None]/255
            bl=cv2.resize(cv2.GaussianBlur(small,(0,0),5),(w,h)); im=(im*(1-o)+bl*o).astype(np.uint8)
        lm=RT.mask(fr)
        if lm is not None:
            lm&=~cv2.dilate(ath,np.ones((7,7),np.uint8)); o=cv2.GaussianBlur(lm,(0,0),3).astype(np.float32)[...,None]/255; bl=cv2.resize(cv2.GaussianBlur(small,(0,0),2.6),(w,h)); im=(im*(1-o)+bl*o).astype(np.uint8)
        A=np.float32([[W/cw,0,-X[i]*W/cw],[0,Hh/ch,-Y[i]*Hh/ch]]); im=cv2.warpAffine(im,A,(W,Hh),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        im=cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),1.6),-.45,0); enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); print(name,n,'fot zoom',round(W/cw,2),'terceros en',nb,'rotulo',getattr(RT,'n',0),flush=True)
if __name__=='__main__':
    for x in (sys.argv[1].split(',') if len(sys.argv)>1 else SHOTS): run(x)
