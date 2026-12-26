"""Dimensioned review sheet using the project's software CAD renderer."""
import layout as a
from PIL import Image, ImageDraw, ImageFont
import matplotlib.font_manager as fonts
import render

a.build()
data=render.mesh()
paper=Image.new('RGB',(2460,1590),'#f7f7f1')
d=ImageDraw.Draw(paper)
ink,sub,accent='#153b34','#4c645c','#a94c24'


def label(x,y,string,size=29,bold=False,color=ink,anchor='la'):
    font=ImageFont.truetype(fonts.findfont(fonts.FontProperties(family='DejaVu Sans',
                            weight='bold' if bold else 'normal')),size)
    d.text((x,y),string,font=font,fill=color,anchor=anchor)


def line(x,y,u,v):
    d.line((x,y,u,v),fill='#b4c4b9',width=2)


def paste(scene,x,y):
    paper.paste(scene,(x,y),scene)


rev = '04C' if a.CUSTOM else '04B'
label(80,50,f'MATCHA    /    {rev}      •      MECHANICAL REVIEW',25,True,accent)
label(80,96,'Three independent load paths',58,True)
label(2375,55,'UNPOWERED FIT STUDY',26,True,accent,'ra')
label(2375,110,'Millimetres    /    Nominal envelopes',25,False,sub,'ra')
line(80,190,2380,190)
line(1570,230,1570,1440)
# Suppress the front skin for the large interior view.
hidden=['front','roof','hatch','pull','hatch_lug','hatch_link','PSEN_b_tongue','post00','post10']
paste(render.render(data,1540,1170,1.50,(.45,-1,.48),(0,18,252),70,hidden),10,205)
label(80,1380,'Interior view   /   front and roof hidden, head parked up',27,True)
label(80,1426,'Base 680 × 510    ·    height 546    ·    depth with emergency stop 595',26,False,sub)
label(1630,231,'01     /     WEIGHING MODULES',25,True,accent)
for i,(title,detail) in enumerate([
    ('LC3    Dry assembly at left','Sartorius WZB1403-NC  ·  1,400 g'),
    ('LC1    Cup at centre','Sartorius WZB1403-NC  ·  1,400 g'),
    ('LC2    Water pan at right','A&D AD-4212C-3000  ·  3,200 g')]):
    label(1630,300+110*i,title,29,True)
    label(1630,342+110*i,detail,27,False,sub)
line(1630,660,2380,660)
label(1630,708,'02     /     CUSTOM VESSEL REQUEST' if a.CUSTOM else '02     /     HEATER FOOTPRINT',25,True,accent)
hot={k:v for k,v in data.items() if k.startswith(('heater_','OEM_element','vented_pan','outlet_transition'))}
paste(render.render(hot,750,455,5.0 if a.CUSTOM else 4.02,(.38,-.65,-1),(a.XW,-16,275)),1630,768)
if a.CUSTOM:
    label(1630,1238,'60 × 60 × 10 heater space',31,True)
    label(1630,1296,'70 × 70 floor   ·   38 walls   ·   3° slope',25,False,sub)
    label(1630,1342,'24 V DC   /   200 W inquiry',26,False,sub)
    label(1630,1391,'No verified module. Keep unpowered.',25,True,accent)
else:
    label(1630,1238,'Two 100 × 50 dry-side films',31,True)
    label(1630,1296,'110 × 110 floor    ·    2 gap    ·    3° slope',25,False,sub)
    label(1630,1342,'75 W each at 24 V nominal',26,False,sub)
    label(1630,1391,'Failed nominal cycle study. Keep unpowered.',25,True,accent)
line(80,1495,2380,1495)
label(80,1523,'Fit and access review only. No fabrication release for powered or food use.',25,False,sub)
label(2375,1523,f'REV {rev}     /     01',25,True,sub,'ra')
paper.save(a.HERE/(a.STEM+'.png'),optimize=True)
