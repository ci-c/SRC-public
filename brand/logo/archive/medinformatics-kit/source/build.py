import os, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb
from colors import cr

F=0.28            # curve control fraction  -> AUC ~ 0.854
SIGNAL='#E5401C'
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')+'/'

# ---------- text outlining ----------
class Face:
    def __init__(self, fn):
        p=FD+fn
        self.tt=TTFont(p); self.gs=self.tt.getGlyphSet(); self.order=self.tt.getGlyphOrder()
        self.upem=self.tt['head'].unitsPerEm; self.cap=self.tt['OS/2'].sCapHeight/self.upem
        self.font=hb.Font(hb.Face(hb.Blob.from_file_path(p)))
    def shape(self, text, size, x=0.0, y=0.0, tracking=0.0):
        buf=hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern":True,"liga":True})
        sc=size/self.upem; cx=0.0; parts=[]
        nt=lambda v: ('%.2f'%v).rstrip('0').rstrip('.')
        for info,pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen=SVGPathPen(self.gs, ntos=nt)
            tp=TransformPen(pen,(sc,0,0,-sc,x+(cx+pos.x_offset)*sc,y-pos.y_offset*sc))
            self.gs[self.order[info.codepoint]].draw(tp)
            parts.append(pen.getCommands()); cx+=pos.x_advance+tracking*self.upem
        w=(cx-tracking*self.upem)*sc if parts else 0
        return ''.join(parts), w

TITLE=Face('Montserrat-600.ttf'); SUB=Face('Montserrat-600.ttf'); AFF=Face('Montserrat-400.ttf')

# ---------- mark geometry ----------
def curve_pts(L,T,s,f):
    return (L,T+s),(L,T+f*s),(L+f*s,T),(L+s,T)
def mid_pt(P):
    return tuple((P[0][i]+3*P[1][i]+3*P[2][i]+P[3][i])/8 for i in (0,1))
def bez_d(P): return f"M{P[0][0]:.3f},{P[0][1]:.3f}C{P[1][0]:.3f},{P[1][1]:.3f} {P[2][0]:.3f},{P[2][1]:.3f} {P[3][0]:.3f},{P[3][1]:.3f}"

def mark(x0,y0,M,c,uid,f=F,wk=8,offk=7,rk=11,gk=4):
    """Primary mark: L-shaped axes + ROC curve + lens + operating-point dot. Bounding box = M x M.
    Curve stroke and lens are clipped by the chance diagonal so both ends are flush with it."""
    w=M*wk/120; off=M*offk/120; r=M*rk/120; gp=M*gk/120
    L=x0+w+off+w/2; T=y0+w/2; s=M-w-off-w/2
    P=curve_pts(L,T,s,f); mx,my=mid_pt(P); d=bez_d(P)
    B=T+s; R=L+s; cc=L+B; e=6.0
    clip=f'{x0-e:.2f},{y0-e:.2f} {cc-(y0-e):.2f},{y0-e:.2f} {x0-e:.2f},{cc-(x0-e):.2f}'
    ax=f'M{x0+w/2:.3f},{y0:.3f}V{y0+M-w/2:.3f}H{x0+M:.3f}'
    return (f'<defs><mask id="m{uid}" maskUnits="userSpaceOnUse" x="{x0-2:.2f}" y="{y0-2:.2f}" width="{M+4:.2f}" height="{M+4:.2f}">'
            f'<rect x="{x0-2:.2f}" y="{y0-2:.2f}" width="{M+4:.2f}" height="{M+4:.2f}" fill="#fff"/>'
            f'<circle cx="{mx:.3f}" cy="{my:.3f}" r="{r+gp:.3f}" fill="#000"/></mask>'
            f'<clipPath id="c{uid}"><polygon points="{clip}"/></clipPath></defs>'
            f'<g mask="url(#m{uid})"><g clip-path="url(#c{uid})"><path d="{d}Z" fill="{c["lens"]}"/>'
            f'<path d="{d}" fill="none" stroke="{c["curve"]}" stroke-width="{w:.3f}"/></g></g>'
            f'<path d="{ax}" fill="none" stroke="{c["axes"]}" stroke-width="{w:.3f}"/>'
            f'<circle cx="{mx:.3f}" cy="{my:.3f}" r="{r:.3f}" fill="{c["dot"]}"/>')

def tile(x0,y0,M,c,uid,f=F,inset=0.19,rad=0.22,rk=0.125,wk=0.0,curve=False):
    """Micro mark / favicon: filled tile, lens + dot (no axes)."""
    s=M*(1-2*inset); L=x0+M*inset; T=y0+M*inset
    P=curve_pts(L,T,s,f); mx,my=mid_pt(P); d=bez_d(P)
    r=M*rk
    o=f'<rect x="{x0:.3f}" y="{y0:.3f}" width="{M:.3f}" height="{M:.3f}" rx="{M*rad:.3f}" fill="{c["bg"]}"/>'
    o+=f'<path d="{d}Z" fill="{c["lens"]}"/>'
    o+=f'<circle cx="{mx:.3f}" cy="{my:.3f}" r="{r:.3f}" fill="{c["dot"]}"/>'
    return o

# ---------- colourways ----------
NAVY='#092A6D'; T1='#2E57B4'; T2='#5270B4'; T3='#9BB8FD'; T4='#CEDCFD'; GREY='#939694'; GREYT='#D5D4D0'
SIGNAL_D='#FF6B47'
# A = strictly inside the university palette; B = same + coral accent dot (extra colour needs PR-office approval)
WAYS={
 'A':dict(name='Brand',          lens=T1, dot_l=NAVY,   dot_d='#FFFFFF', sub_l=T2),
 'B':dict(name='Brand + Signal', lens=T1, dot_l=SIGNAL, dot_d=SIGNAL_D,  sub_l=T2),
}
def theme(way,mode):
    w=WAYS[way]
    if mode=='light': return dict(axes=NAVY,curve=NAVY,lens=w['lens'],dot=w['dot_l'],title=NAVY,sub=w['sub_l'],bg='#FFFFFF')
    if mode=='dark':  return dict(axes='#FFFFFF',curve='#FFFFFF',lens=T3,dot=w['dot_d'],title='#FFFFFF',sub=T3,bg=NAVY)
    if mode=='black': return dict(axes='#000',curve='#000',lens='#000',dot='#000',title='#000',sub='#000',bg='#FFFFFF')
    if mode=='white': return dict(axes='#fff',curve='#fff',lens='#fff',dot='#fff',title='#fff',sub='#fff',bg='#000000')

# ---------- text for each language ----------
TXT={
 'en':dict(title='Medical Informatics', sub='STUDENT RESEARCH CIRCLE', aff='Department of Medical Informatics and Physics · NWSMU n.a. I.I. Mechnikov'),
 'ru':dict(title='Медицинская информатика', sub='СТУДЕНЧЕСКИЙ НАУЧНЫЙ КРУЖОК', aff='Кафедра медицинской информатики и физики · СЗГМУ им. И.И. Мечникова'),
}
TRK_SUB=0.12

def lockup_h(t,lang,full=False,M=96.0,uid='h'):
    tx=TXT[lang]; gap=M*0.34
    ts=M*0.355; ss=M*0.150; as_=M*0.128
    lines=[]
    capT=TITLE.cap*ts; capS=SUB.cap*ss; capA=AFF.cap*as_
    g1=M*0.135; g2=M*0.15
    block=capT+g1+capS+((g2+capA) if full else 0)
    top=(M-block)/2
    x=M+gap
    yT=top+capT; yS=yT+g1+capS; yA=yS+g2+capA
    dT,wT=TITLE.shape(tx['title'],ts,x,yT,tracking=-0.008)
    dS,wS=SUB.shape(tx['sub'],ss,x,yS,tracking=TRK_SUB)
    o=mark(0,0,M,t,uid)
    o+=f'<path d="{dT}" fill="{t["title"]}"/><path d="{dS}" fill="{t["sub"]}"/>'
    W=x+max(wT,wS)
    if full:
        dA,wA=AFF.shape(tx['aff'],as_,x,yA)
        o+=f'<path d="{dA}" fill="{t["sub"]}"/>'; W=max(W,x+wA)
    return o,W,M

def lockup_c(t,lang,M=96.0,uid='c'):
    """Compact: mark + name only (no descriptor) for narrow placements."""
    tx=TXT[lang]; gap=M*0.30; ts=M*0.40
    cap=TITLE.cap*ts; x=M+gap; yT=(M+cap)/2
    dT,wT=TITLE.shape(tx['title'],ts,x,yT,tracking=-0.008)
    return mark(0,0,M,t,uid)+f'<path d="{dT}" fill="{t["title"]}"/>', x+wT, M

def lockup_v(t,lang,M=120.0,uid='v'):
    tx=TXT[lang]; ts=M*0.27; ss=M*0.100
    capT=TITLE.cap*ts; capS=SUB.cap*ss
    g0=M*0.30; g1=M*0.13
    dT,wT=TITLE.shape(tx['title'],ts,0,0,tracking=-0.008)
    dS,wS=SUB.shape(tx['sub'],ss,0,0,tracking=TRK_SUB)
    W=max(M,wT,wS)
    xM=(W-M)/2
    yT=M+g0+capT; yS=yT+g1+capS
    dT,wT=TITLE.shape(tx['title'],ts,(W-wT)/2,yT,tracking=-0.008)
    dS,wS=SUB.shape(tx['sub'],ss,(W-wS)/2,yS,tracking=TRK_SUB)
    o=mark(xM,0,M,t,uid)+f'<path d="{dT}" fill="{t["title"]}"/><path d="{dS}" fill="{t["sub"]}"/>'
    return o,W,yS

def svg(inner,W,H,title,pad=0.0,bg=None):
    W2,H2=W+2*pad,H+2*pad
    b=f'<rect x="{-pad:.2f}" y="{-pad:.2f}" width="{W2:.2f}" height="{H2:.2f}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W2:.2f}" height="{H2:.2f}" viewBox="{-pad:.2f} {-pad:.2f} {W2:.2f} {H2:.2f}" role="img">'
            f'<title>{title}</title>{b}{inner}</svg>')

if __name__=='__main__':
    os.makedirs('out/svg',exist_ok=True)
    jobs=[]
    for way in 'AB':
        for mode in ('light','dark','black','white') if way=='A' else ('light','dark'):
            t=theme(way,mode); M=96.0
            jobs.append((f'mark-{way}-{mode}', mark(0,0,M,t,'k'),M,M,t,mode))
    for way in 'AB':
        for lang in ('en','ru'):
            for mode in ('light','dark','black','white') if way=='A' else ('light','dark'):
                t=theme(way,mode)
                o,W,H=lockup_h(t,lang,False,uid='h'); jobs.append((f'lockup-horizontal-{lang}-{way}-{mode}',o,W,H,t,mode))
        for mode in ('light','dark','black','white') if way=='A' else ('light','dark'):
            t=theme(way,mode)
            o,W,H=lockup_h(t,'en',True,M=112,uid='f'); jobs.append((f'lockup-full-en-{way}-{mode}',o,W,H,t,mode))
            o,W,H=lockup_h(t,'ru',True,M=112,uid='g'); jobs.append((f'lockup-full-ru-{way}-{mode}',o,W,H,t,mode))
            o,W,H=lockup_v(t,'en'); jobs.append((f'lockup-stacked-en-{way}-{mode}',o,W,H,t,mode))
            o,W,H=lockup_c(t,'en',uid='ce'); jobs.append((f'lockup-compact-en-{way}-{mode}',o,W,H,t,mode))
            o,W,H=lockup_c(t,'ru',uid='cr'); jobs.append((f'lockup-compact-ru-{way}-{mode}',o,W,H,t,mode))
    for name,o,W,H,t,mode in jobs:
        open(f'out/svg/{name}.svg','w').write(svg(o,W,H,name))
        pad=H*0.25
        bg=t['bg'] if mode in('dark','white') else '#FFFFFF'
        open(f'out/_prev_{name}.svg','w').write(svg(o,W,H,name,pad=pad,bg=bg))
    print(len(jobs),'svgs')

def micro_svg(way='A',size=96.0):
    w=WAYS[way]
    c=dict(bg=NAVY,lens=T3,dot=w['dot_d'])
    return svg(tile(0,0,size,c,'t'),size,size,'micro')

def avatar_svg(way='A',S=512.0,frac=0.56):
    t=theme(way,'dark'); M=S*frac; o=(S-M)/2
    inner=f'<rect width="{S}" height="{S}" fill="{NAVY}"/>'+mark(o,o,M,t,'av')
    return svg(inner,S,S,'avatar')
