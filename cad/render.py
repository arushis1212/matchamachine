"""Software orthographic renderer for the design sheet (no GPU, GUI or external assets)."""
from math import cos, sin, pi
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import machine as m
import matplotlib.font_manager as fm

@njit
def draw(xyz, tris, shade, depths, pixels):
    h,w = depths.shape
    for k in range(len(tris)):
        a,b,c = tris[k]
        x,y,z = xyz[a]
        dx,dy,dz = xyz[b]-xyz[a]
        ex,ey,ez = xyz[c]-xyz[a]
        det = dx*ey - ex*dy
        if abs(det)<1e-7:
            continue
        for j in range(max(0,int(min(y,y+dy,y+ey))), min(h,1+int(max(y,y+dy,y+ey)))):
            for i in range(max(0,int(min(x,x+dx,x+ex))), min(w,1+int(max(x,x+dx,x+ex)))):
                u = ((i-x)*ey-(j-y)*ex)/det
                v = ((j-y)*dx-(i-x)*dy)/det
                if u >= -1e-6 and v >= -1e-6 and u+v <= 1.000001:
                    d = z+u*dz+v*ez
                    if d > depths[j,i]:
                        depths[j,i] = d
                        pixels[j,i] = shade[k]


@njit
def ambient(z,pixels):
    h,w=z.shape
    for j in range(60,h-60):
        for i in range(60,w-60):
            if z[j,i]<-9990:
                continue
            shade=0.
            for k in range(12):
                a = k*pi/6
                for dist,weight in [(4,.028),(14,.028),(32,.018),(58,.012)]:
                    dz=z[j+round(dist*sin(a)),i+round(dist*cos(a))]-z[j,i]
                    shade += max(0.,min(1.,dz/dist-.45))*weight
            pixels[j,i] *= max(.58,1-shade)


def mesh():
    res={}
    for n,(s,color) in m.parts.items():
        if n in {"feed_screw", "stirrer"}:  # hidden inside the cassette
            continue
        v,f=s.tessellate(.22,.32)
        v=np.array([p.toTuple() for p in v])
        tri=np.array(f,np.int32)
        coords=v[tri]
        norm=np.cross(coords[:,1]-coords[:,0],coords[:,2]-coords[:,0])
        norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-8)
        res[n]=(v,tri,norm,color)
    return res


def render(data, w,h, scale, eye, center, up=0, omit=()):
    forward=np.array(eye)/np.linalg.norm(eye)
    right=np.cross([0,0,1],forward)
    right/=np.linalg.norm(right)
    proj=np.stack((right,np.cross(right,forward),forward),1)
    img=np.full((h,w,3),0.,dtype=float)
    depth=np.full((h,w),-1e4)
    transparent=[]
    for n,(vertices,tri,normal,c) in data.items():
        if n in omit: continue
        pts=(vertices-center+[0,0,up if n in m.moving else 0]) @ proj *scale+[w/2,h/2,0]
        rgb=np.array(list(bytes.fromhex(c)))
        cosines = normal @ proj
        light=cosines @ np.array([-.42,-.82,.39])
        glint=np.maximum(0,cosines @ np.array([-.5,-.34,.795]))**22
        metal = c in (m.STEEL,m.GOLD)
        shade=rgb*(.80+.26*light[:,None])+glint[:,None]*(54 if metal else 29)
        if metal:
            shade+= (np.sin(cosines[:,0]*9+cosines[:,1]*2)*18+10)[:,None]
        if c==m.GLASS:
            transparent.append((pts,tri,shade))
        else:
            draw(pts,tri,shade,depth,img)
    ambient(depth,img)
    alpha=np.where(depth>-1e4,255.,0.)
    for pts,tri,shade in transparent:
        d=np.full_like(depth,-1e4)
        layer=np.zeros_like(img)
        draw(pts,tri,shade,d,layer)
        mask=d>depth
        weight=.12
        factor=alpha[mask,None]/255
        img[mask]=(layer[mask]*weight+img[mask]*(1-weight)*factor)/(weight+(1-weight)*factor)
        alpha[mask]=255*(weight+(1-weight)*factor[:,0])
    return Image.fromarray(np.clip(np.dstack((img,alpha)),0,255).astype('uint8'))


def sheet(data):
    canvas=Image.new('RGB',(2600,1720),'#f6f6ef')
    d=ImageDraw.Draw(canvas)
    ink='#183d33'
    grey='#47635a'
    orange='#ac5c2c'
    def label(x,y,txt,size=28,bold=False,col=ink,anchor='la'):
        f=ImageFont.truetype(fm.findfont(fm.FontProperties(family='DejaVu Sans',weight='bold' if bold else 'normal')),size)
        d.text((x,y),txt,font=f,fill=col,anchor=anchor)
    def line(points,color=grey,w=2):
        d.line(points,fill=color,width=w)
    def ruler(x,y,x2,y2,text):
        line([(x,y),(x2,y2)])
        for a,b in ((x,y),(x2,y2)):
            line([(a-9,b+9),(a+9,b-9)],w=3)
        label((x+x2)//2 if x!=x2 else x+19,(y+y2)//2-11 if y==y2 else (y+y2)//2,
              text,26,True,grey,'ms' if y==y2 else 'lm')
    label(90,62,"MATCHA   /   03",28,True,orange)
    label(90,113,"Single-cup brewer",78,True)
    label(2510,65,"MECHANICAL STUDY     /     MILLIMETRES",25,True,grey,'ra')
    label(2510,135,"Concept only   ·   Do not fabricate from this sheet",29,False,ink,'ra')
    line([(90,244),(2510,244)])
    # Ground contact shadow under the raised view.
    shadow=Image.new('L',canvas.size,0)
    ImageDraw.Draw(shadow).ellipse((135,1265,1480,1485),fill=70)
    canvas.paste('#253428',(0,0,*canvas.size),shadow.filter(ImageFilter.GaussianBlur(40)))
    def place(im,x,y):
        canvas.paste(im,(x,y),im)
    place(render(data,1510,1290,2.80,(.55,-1,.45),(0,22,149),up=70),45,251)
    line([(1550,304),(1550,1500)],'#c7d2c9',2)
    label(1620,302,'01   /   FRONT ELEVATION',25,True,orange)
    place(render(data,820,820,2.10,(0,-1,0),(0,0,149)),1610,346)
    ruler(1674,1157,2366,1157,'330')
    ruler(2390,395,2390,1117,'344')
    label(1620,1190,'02   /   CUP SECTION      ·      144 ACROSS GRIPS',25,True,orange)
    def p(x,z): return 1855+4*x,1520-4*z
    line([p(-40,60),p(-40,0),p(40,0),p(40,60)],ink,8)
    for side in (-1,1):
        line([p(side*41,33),p(side*46,33)],ink,28)
        x1,x2=sorted((1855+4*side*45,1855+4*side*72))
        d.rounded_rectangle((x1,1356,x2,1420),radius=10,fill='#577658')
        line([p(side*69,26),p(side*69,21)],'#577658',22)
    line([p(-39,12),p(39,12)],'#729680',4)
    line([p(0,60),p(0,10)],grey,9)
    d.rounded_rectangle([p(-20,10.6),p(20,5)],radius=10,fill=orange)
    ruler(1695,1580,2015,1580,'Ø80')
    label(1855,1255,'60 deep',23,True,grey,'ms')
    for j,(term,val) in enumerate([("Head Ø","40"),("Rear offset","8"),("Floor gap","5"),("Travel","70"),("Rim clear","15")]):
        label(2180,1290+j*54,term,25,False,grey)
        label(2500,1290+j*54,val,26,True,ink,'ra')
    label(90,1530,'FILL POSITION     /     TRANSPARENT GUARDS',25,True,orange)
    label(90,1587,'Screened powder at left    /    Raised whisk at centre    /    Gravity outlet at right',27,False,ink)
    label(2510,1640,'Front view shows the head down.   Footprint with pan 330 × 252.',24,False,grey,'ra')
    canvas.save(m.OUT/'overview.png', optimize=True)

if __name__=='__main__':
    m.build()
    sheet(mesh())
