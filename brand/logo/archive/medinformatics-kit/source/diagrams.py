import sys; sys.path.insert(0,'.')
import build
from build import *

NAVY_='#092A6D'
LAB=Face('Montserrat-600.ttf'); LABR=Face('Montserrat-400.ttf')

def label(text,x,y,size=15,anchor='start',color=NAVY_,face=None,bold=True):
    fc=face or (LAB if bold else LABR)
    d,w=fc.shape(text,size,0,0)
    dx={'start':0,'middle':-w/2,'end':-w}[anchor]
    d,w=fc.shape(text,size,x+dx,y)
    return f'<path d="{d}" fill="{color}"/>'

def line(x1,y1,x2,y2,c=NAVY_,w=1.2,dash=None,op=1):
    da=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}"{da} opacity="{op}"/>'

def construction():
    M=480.0; x0=130.0; y0=96.0; W=720; H=680
    w=M*8/120; off=M*7/120; r=M*11/120; gp=M*4/120; f=F
    L=x0+w+off+w/2; T=y0+w/2; s=M-w-off-w/2; B=T+s; R=L+s
    P=curve_pts(L,T,s,f); mx,my=mid_pt(P)
    base=dict(axes='#CEDCFD',curve='#9BB8FD',lens='#E4ECFE',dot='#9BB8FD')
    o=f'<rect width="{W}" height="{H}" fill="#fff"/>'
    o+=mark(x0,y0,M,base,'cn')
    # bbox + data square
    o+=f'<rect x="{x0}" y="{y0}" width="{M}" height="{M}" fill="none" stroke="{NAVY_}" stroke-width="1" stroke-dasharray="6 5" opacity=".55"/>'
    o+=f'<rect x="{L:.2f}" y="{T:.2f}" width="{s:.2f}" height="{s:.2f}" fill="none" stroke="{NAVY_}" stroke-width="1" stroke-dasharray="2 4" opacity=".55"/>'
    # chance diagonal (solid), minor diagonal (dashed)
    o+=line(L,B,R,T,w=1.6)
    o+=line(L,T,R,B,w=1.2,dash='7 5',op=.8)
    # control polygon
    for a,b in ((P[0],P[1]),(P[1],P[2]),(P[2],P[3])): o+=line(a[0],a[1],b[0],b[1],w=1.1,op=.9)
    for i,p in enumerate(P):
        o+=f'<rect x="{p[0]-4.5:.2f}" y="{p[1]-4.5:.2f}" width="9" height="9" fill="#fff" stroke="{NAVY_}" stroke-width="1.5"/>'
    # curve centreline
    o+=f'<path d="{bez_d(P)}" fill="none" stroke="{NAVY_}" stroke-width="1.8"/>'
    # dot, ring
    o+=f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{r:.2f}" fill="none" stroke="{NAVY_}" stroke-width="1.5"/>'
    o+=f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{r+gp:.2f}" fill="none" stroke="{NAVY_}" stroke-width="1" stroke-dasharray="3 3"/>'
    o+=f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="3" fill="{NAVY_}"/>'
    # top dimension strip: axis stroke | gap | curve stroke
    ys=y0-34
    xs=[x0,x0+w,x0+w+off,x0+w+off+w]
    for x in xs: o+=line(x,ys-8,x,y0+M+ (0),w=0.8,op=.35,dash='2 3')
    for a,b,t in ((xs[0],xs[1],'w'),(xs[1],xs[2],'g'),(xs[2],xs[3],'w')):
        o+=line(a,ys,b,ys,w=1.4)
        o+=line(a,ys-5,a,ys+5,w=1.4); o+=line(b,ys-5,b,ys+5,w=1.4)
        o+=label(t,(a+b)/2,ys-12,16,'middle')
    # labels of points
    names=['P0','P1','P2','P3']
    offs=[(-34,22),(-44,6),(-6,-14),(10,-10)]
    for n,p,(dx,dy) in zip(names,P,offs): o+=label(n,p[0]+dx,p[1]+dy,14)
    # f s handle label
    o+=label('f·s',L-52,(P[0][1]+P[1][1])/2+6,14)
    # dot labels
    o+=line(mx+r*0.71,my-r*0.71,mx+r*0.71+60,my-r*0.71-48,w=1.1)
    o+=label('r',mx+r*0.71+66,my-r*0.71-48,15)
    o+=line(mx+(r+gp)*0.71,my+(r+gp)*0.71,mx+(r+gp)*0.71+54,my+(r+gp)*0.71+40,w=1.1)
    o+=label('r + k',mx+(r+gp)*0.71+60,my+(r+gp)*0.71+50,15)
    # J label: minor diagonal / operating point
    o+=label('J',L+s*0.55+8,T+s*0.55+34,15)
    o+=label('chance',L+0.70*s+14,B-0.70*s+30,13,bold=False)
    # side legend text (outlined)
    lx=x0+M+30; 
    return svg(o,W,H,'construction')

def marker(n,x,y,rr=16):
    d,w=LAB.shape(str(n),17,0,0)
    d,w=LAB.shape(str(n),17,x-w/2,y+6)
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rr}" fill="#fff" stroke="{NAVY_}" stroke-width="2"/><path d="{d}" fill="{NAVY_}"/>'

def concept():
    M=420.0; x0=96.0; y0=64.0; W=620; H=580
    t=theme('A','light')
    w=M*8/120; off=M*7/120; r=M*11/120
    L=x0+w+off+w/2; T=y0+w/2; s=M-w-off-w/2; B=T+s; R=L+s
    P=curve_pts(L,T,s,F); mx,my=mid_pt(P)
    o=f'<rect width="{W}" height="{H}" fill="#fff"/>'+mark(x0,y0,M,t,'cc')
    o+=label('FALSE POSITIVE RATE  \u2192',x0+M/2+10,y0+M+50,13,'middle')
    d,wd=LAB.shape('TRUE POSITIVE RATE  \u2192',13,0,0)
    o+=f'<g transform="translate({x0-38:.2f},{y0+M/2:.2f}) rotate(-90)"><path d="{LAB.shape("TRUE POSITIVE RATE  \u2192",13,-wd/2,0)[0]}" fill="{NAVY_}"/></g>'
    # 1 operating point: marker up-left of the dot with a short leader
    px,py=mx-r-46,my-r-30
    o+=line(px+11,py+11,mx-r*0.72,my-r*0.72,w=1.4)+marker(1,px,py)
    # 2 curve: above the top run
    cx_,cy_=L+0.66*s,T-w/2-26
    o+=line(cx_,cy_+16,cx_,T-w/2+1,w=1.4)+marker(2,cx_,cy_)
    # 3 lens: inside
    o+=marker(3,L+0.40*s,T+0.41*s,16)
    # 4 chance line: below the diagonal with a leader
    u=0.74; dx,dy=L+u*s,B-u*s
    o+=line(dx+3,dy+3,dx+26,dy+26,w=1.4)+marker(4,dx+34,dy+34)
    return svg(o,W,H,'concept')

if __name__=='__main__':
    import os; os.makedirs('out/extra',exist_ok=True)
    open('out/extra/construction.svg','w').write(construction())
    open('out/extra/concept.svg','w').write(concept())
