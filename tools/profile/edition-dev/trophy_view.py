"""A small renderer, only to look at the cup: metal with a made-up sky, no game involved."""
import math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import trophy_shape as cup3d, trophy_surface as atlas
TEX=np.asarray(atlas.color(),np.float32)/255
def sky(d):
    y=d[...,1]; up=np.clip(y,0,1)[...,None]; dn=np.clip(-y,0,1)[...,None]
    c=np.array([.95,.95,.95])*(.62+.75*up)+np.array([.10,.08,.06])*dn
    key=np.clip((d*np.array([.45,.65,.61])).sum(-1),0,1)[...,None]; rim=np.clip((d*np.array([-.8,.3,-.4])).sum(-1),0,1)[...,None]
    return c*.80+2.2*key**24+.55*key**4+.5*rim**6
def draw(size,yaw,pitch,scale=1.0,bg=(236,236,236),ss=3,cy=.77):
    W,H=size[0]*ss,size[1]*ss; img=np.ones((H,W,3),np.float32)*np.array(bg,np.float32)/255; Z=np.full((H,W),-1e9,np.float32)
    a,b=math.radians(yaw),math.radians(pitch); R=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]])@np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); s=H/1.75*scale
    m=cup3d.build()
    for part,(v,t) in enumerate(m.parts):
        P=(np.array([x[0] for x in v])-[0,cy,0])@R.T; N=np.array([x[1] for x in v])@R.T; U=np.array([x[2] for x in v]); X=W/2+P[:,0]*s; Y=H/2-P[:,1]*s
        for i,j,k in t:
            x0,x1=int(max(0,min(X[i],X[j],X[k]))),int(min(W-1,max(X[i],X[j],X[k])))+1; y0,y1=int(max(0,min(Y[i],Y[j],Y[k]))),int(min(H-1,max(Y[i],Y[j],Y[k])))+1
            den=(Y[j]-Y[k])*(X[i]-X[k])+(X[k]-X[j])*(Y[i]-Y[k])
            if den>=0 or x1<=x0 or y1<=y0: continue   # back side
            yy,xx=np.mgrid[y0:y1,x0:x1]+.5; w0=((Y[j]-Y[k])*(xx-X[k])+(X[k]-X[j])*(yy-Y[k]))/den; w1=((Y[k]-Y[i])*(xx-X[k])+(X[i]-X[k])*(yy-Y[k]))/den; w2=1-w0-w1; z=w0*P[i,2]+w1*P[j,2]+w2*P[k,2]
            ok=(w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)&(z>Z[y0:y1,x0:x1])
            if not ok.any(): continue
            w=np.stack([w0,w1,w2],-1)[ok]; n=w @ N[[i,j,k]]; n/=np.linalg.norm(n,axis=1,keepdims=True); uv=w @ U[[i,j,k]]
            base=TEX[(uv[:,1]*1023).astype(int).clip(0,1023),(uv[:,0]*1023).astype(int).clip(0,1023)]**2.2
            r=2*n[:,2:3]*n-np.array([0,0,1]); fres=(1-np.clip(n[:,2:3],0,1))**5; isball=(uv[:,1:2]>.5)|~np.isin((uv[:,0:1]*8).astype(int),(3,4))
            metal=sky(r)*(base+(1-base)*fres*.6); dif=np.clip(n @ np.array([.45,.65,.61]),0,1)[:,None]*.95+.20; matte=base*dif+.03+.28*np.clip((r*np.array([.45,.65,.61])).sum(-1,keepdims=True),0,1)**30+.10*fres*(~(uv[:,1:2]>.5))
            c=np.where(isball,matte,metal*.85+base*dif*.22); q=img[y0:y1,x0:x1]; q[ok]=np.clip(c,0,1)**(1/2.2); Z[y0:y1,x0:x1][ok]=z[ok]
    return Image.fromarray((img*255).astype(np.uint8)).resize(size,Image.LANCZOS)
if __name__=="__main__":
    S=Image.new("RGB",(1800,1200),(236,236,236)); S.paste(draw((800,1200),0,8),(0,0)); S.paste(draw((600,800),36,14),(800,0)); S.paste(draw((400,800),90,8,.8),(1400,0))
    S.paste(draw((500,400),0,10,.85,(62,20,36)),(800,800)); S.paste(draw((500,400),24,-10,.40,(70,104,48)),(1300,800)); S.save("cup.png")
