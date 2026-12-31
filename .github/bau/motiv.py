"""Zeichnet ein Bild, wenn keine Foto mitkommt, und schneidet Fotos auf die vier Formate zu."""
import math,random,zlib
from PIL import Image,ImageDraw,ImageOps
G={'':(1600,900),'-4x3':(1200,900),'-1x1':(1200,1200),'-teilen':(1200,630),'-klein':(800,450)}
def _huegel(d,b,h,y,amp,phase,farbe,f=1.0):
    d.polygon([(0,h)]+[(x,y+amp*math.sin(x/b*math.pi*2*f+phase)+amp*.4*math.sin(x/b*math.pi*5*f+phase*2)) for x in range(0,b+9,8)]+[(b,h)],fill=farbe)
def _tanne(d,x,y,s):
    d.rectangle((x-6*s,y-14*s,x+6*s,y+14*s),fill='#3a1a1c')
    for w,o,u in((46,0,46),(36,-36,42),(25,-70,48)):
        d.polygon([(x-w*s,y+o*s),(x+w*s,y+o*s),(x,y+(o-u)*s)],fill='#0f3f2b');d.polygon([(x,y+o*s),(x+w*s,y+o*s),(x,y+(o-u)*s)],fill='#1d6b45')
def zeichne(art,name,b,h):
    r=random.Random(zlib.crc32(name.encode()));k=2;B,H=b*k,h*k;o,u=r.choice([((255,159,147),(255,225,154)),((126,200,227),(255,240,205)),((255,190,150),(255,236,190))])
    im=Image.new('RGB',(B,H));d=ImageDraw.Draw(im)
    for y in range(H):t=min(1,y/(H*.75));d.line((0,y,B,y),fill=tuple(int(o[i]+(u[i]-o[i])*t) for i in range(3)))
    s=min(B,H);x,y,R=B*r.uniform(.6,.78),H*.33,s*.095;schein=Image.new('RGBA',(B,H),(0,0,0,0));ImageDraw.Draw(schein).ellipse((x-R*1.75,y-R*1.75,x+R*1.75,y+R*1.75),fill=(255,246,210,85));im.paste(schein,(0,0),schein);d=ImageDraw.Draw(im);d.ellipse((x-R,y-R,x+R,y+R),fill='#fff6d2')
    for n,(f,b0) in enumerate((('#e98d94',.50),('#a9628a',.60))):
        p=[(0,H)];x0=-B*.05;w=B/(4+n)
        while x0<B*1.1:p+=[(x0,H*(b0+.06)),(x0+w*.5,H*(b0-r.uniform(.08,.2)*(1-n*.4)))];x0+=w
        d.polygon(p+[(B,H)],fill=f)
    ph=r.uniform(0,6)
    if art=='wasser':
        _huegel(d,B,H,H*.64,H*.012,ph,'#2f8f5b');d.rectangle((0,H*.68,B,H),fill='#0c7f8c')
        for i in range(9):yy=H*(.71+i*.022);l=R*(1.5-i*.12);d.rounded_rectangle((x-l+r.uniform(-1,1)*R*.4,yy,x+l,yy+H*.006),H*.003,fill='#ffe9c2')
        _huegel(d,B,H,H*.92,H*.015,ph+2,'#ffd98f');bx,by=B*.33,H*.76;q=s*.13
        d.polygon([(bx-q,by),(bx+q,by),(bx+q*.7,by+q*.32),(bx-q*.7,by+q*.32)],fill='#c21f4e');d.polygon([(bx-q*.06,by-q*.1),(bx-q*.06,by-q*1.7),(bx+q*.85,by-q*.1)],fill='#fff');d.polygon([(bx-q*.14,by-q*.1),(bx-q*.14,by-q*1.4),(bx-q*.7,by-q*.1)],fill='#ffd3dc')
    else:
        _huegel(d,B,H,H*.68,H*.03,ph,'#2f8f5b')
        if art=='dorf':
            hx=B*.16
            while hx<B*.84:
                w,hh=s*r.uniform(.12,.16),s*r.uniform(.11,.16);yb=H*.80;w2=r.choice(['#fff','#fbeef0','#ffe19a','#ffd3dc']);d.rectangle((hx,yb-hh,hx+w,yb),fill=w2);d.polygon([(hx-w*.1,yb-hh),(hx+w*1.1,yb-hh),(hx+w/2,yb-hh-w*.5)],fill=r.choice(['#c21f4e','#5b2f63','#a9628a']))
                for a in(.18,.58):
                    d.rectangle((hx+w*a,yb-hh*.75,hx+w*(a+.24),yb-hh*.4),fill='#3b2b4a')
                hx+=w*1.22
            tx=B*.45;tw=s*.085;d.rectangle((tx,H*.80-s*.36,tx+tw,H*.80),fill='#f3ddd0');d.rectangle((tx+tw*.5,H*.80-s*.36,tx+tw,H*.80),fill='#cfa9a5');d.polygon([(tx-tw*.12,H*.80-s*.36),(tx+tw*1.12,H*.80-s*.36),(tx+tw/2,H*.80-s*.56)],fill='#5b2f63');d.ellipse((tx+tw*.2,H*.80-s*.32,tx+tw*.8,H*.80-s*.32+tw*.6),fill='#fff6d2')
        _huegel(d,B,H,H*.82,H*.025,ph+2,'#1d6b45',.7)
        for i in range(9 if art!='dorf' else 4):
            seite=i%2;_tanne(d,B*(r.uniform(.02,.26) if seite else r.uniform(.74,.98)),H*r.uniform(.80,.93),s/900*r.uniform(.8,1.35))
    return im.resize((b,h),Image.LANCZOS)
def speichere(slug,ziel,foto=None,art='berge'):
    if foto is not None:foto=ImageOps.exif_transpose(foto).convert('RGB')
    for e,g in G.items():
        im=ImageOps.fit(foto,g,Image.LANCZOS,centering=(.5,.42)) if foto is not None else zeichne(art,slug,*g)
        im.save(ziel/f'{slug}{e}.jpg',quality=84,optimize=True,progressive=True)
