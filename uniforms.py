"""Generate the two sets of unlettered player panels and the player atlases."""
from pathlib import Path
import math
from PIL import Image, ImageDraw
from collection import TEAMS, WHITE, mix, device, apply
from lettering import sheet, word

ROOT = Path(__file__).resolve().parent
SPLITS = dict(JPN=('JA','PAN'), MEX=('MÉX','ICO'), VEN=('VENE','ZUELA'),
              DOM=('REP','DOM'), KOR=('KO','REA'), NED=('NEDER','LAND'),
              ITA=('ITA','LIA'), CAN=('CAN','ADA'), AUS=('AUST','RALIA'),
              PAN=('PAN','AMÁ'), COL=('COLO','MBIA'), ISR=('ISR','AEL'))


def pattern(im, code, color, bounds, step=78):
    x0,y0,x1,y1=bounds
    layer=Image.new('RGBA',(x1-x0,y1-y0))
    d=ImageDraw.Draw(layer)
    s=step
    for j,y in enumerate(range(-s,y1-y0+s,s)):
        for x in range(-s,x1-x0+s,s):
            if code in ('JPN','PUR'):
                for radius in (s//2,s//2-10,s//2-20):
                    d.arc((x-radius,y-radius,x+radius,y+radius),180,360,color,4)
                    d.arc((x+s//2-radius,y+s//2-radius,x+s//2+radius,y+s//2+radius),180,360,color,4)
            elif code in ('MEX','NED'):
                for q in (0,s//2):
                    pts=[(x+i*s//6,y+q+abs(3-i)*s//7) for i in range(7)]
                    for (a,b),(c,e) in zip(pts,pts[1:]):
                        d.line((a,b,c,b,c,e),color,5)
            elif code in ('DOM','USA','PAN'):
                d.polygon((x,y+16,x+24,y,x+24,y+41,x,y+57),color)
            elif code in ('VEN','TPE','CAN'):
                d.line((x,y,x+s//2,y+s//2,x+s,y),color,7)
                d.line((x,y+24,x+s//2,y+s//2+24,x+s,y+24),color,3)
            elif code in ('AUS','COL','ITA'):
                for a in range(0,360,45):
                    r=math.radians(a)
                    d.line([(x+k*math.sin(r),y+k*math.cos(r)) for k in (10,s*.42)],color,6)
            else:
                d.line([(x+i,y+16*math.sin(i*math.tau/s)) for i in range(s+1)],color,5)
    im.paste(layer,(x0,y0),layer)


# Source panel coordinates. The button island ends at about y=284.
# Each tuple is the last left anchor, first right anchor and word centre.
# Keep the short trim lines behind the lettering clear of the counters.
CHEST = {
    'JPN': (501,525,381), 'MEX': (497,523,367),
    'VEN': (497,528,359), 'KOR': (495,530,368),
    'NED': (502,523,369), 'ITA': (498,528,368),
    'CAN': (501,525,380), 'AUS': (499,526,370),
    'PAN': (501,525,372), 'COL': (498,527,365),
    'ISR': (501,525,377),
}

def make(code, away, revised=True, record=None):
    tune=CHEST.get(code) if revised else None
    def piping(d,x,top,c,w):
        if not tune:
            d.line((x,top,x,1024),c,w)
            return
        half={'JPN':93,'NED':76,'PAN':82}[code]
        d.line((x,top,x,tune[2]-half),c,w)
        d.line((x,tune[2]+half,x,1024),c,w)
    def chest(label,x,y,w,h,color,rim,lean,incline):
        word(jersey,label,x,y,w,h,color,rim,lean,incline,gap=26)
        if record is not None:
            mask=Image.new("RGB",jersey.size)
            word(mask,label,x,y,w,h,"white","white",lean,incline,gap=26)
            record.append(mask.getchannel('R'))

    _,light,dark,red,extra,road,slant = TEAMS[code]
    l,n,a,t,p = ('#'+v for v in (light,dark,red,extra,road))
    white = WHITE
    base,ink = (n,l) if away else (l,n)
    if code=='COL' and away:
        base='#ae1631'
    edge = white if code in ('VEN','NED','COL','AUS') else l
    trim = a if code not in ('CAN','ISR') else (t if away else a)
    if code=='NED':
        trim=white if not away else l
    if code=='AUS':
        trim=t if away else n
    shadow=mix(base,ink,.09)
    bright = white if away else n
    capbase = n
    brim = a
    if code in ('VEN','AUS','NED','COL'):
        brim = l if away else n
    if code in ('DOM','PUR','PAN','CAN','KOR') and not away:
        capbase,brim = a,n
    if code in ('ISR','ITA','JPN','TPE'):
        brim = [a,n][away]
    def mark(bg):
        main = l if bg==n else n
        secondary = a if bg!=a else white
        detail = t
        if code=='JPN':
            main = white if bg==n else n
        if code=='DOM':
            main,secondary,detail=(white if bg in (a,n) else n),(n if bg==a else a),t
        if code in ('PUR','USA','KOR','PAN'):
            main=white if bg in (n,a) else n
            secondary=n if bg==a else a
        if code=='CAN':
            main=white if bg==a else main
            secondary=t if bg!=n else a
        if code=='ISR':
            detail=t
        if code=='NED':
            secondary=white
        if code=='ITA' and bg==n:
            secondary='#36dd96'
        if code=='AUS':
            detail=t if bg==n else n
        return device(code,main,secondary,detail)
    symbol=mark(capbase)
    jersey=Image.new('RGB',(2048,1024),base)
    d=ImageDraw.Draw(jersey)
    # Continuous side inserts taper towards the waist.
    for x in (0,1024,2048):
        w=125 if code in ('MEX','USA','ITA','ISR','CAN') else 76
        for off,c in [(12,trim),(0,n if code in ('USA','MEX','ISR','CAN') else shadow)]:
            pts=[(x+sign*(w+off+v),y) for sign,seq in
                 [(1,[(0,-40),(330,0),(510,12),(790,-42),(1024,-23)]),
                  (-1,[(1024,-23),(790,-42),(510,12),(330,0),(0,-40)])] for y,v in seq]
            d.polygon(pts,c)
    # Individual body cuts. The back keeps the middle open for the player.
    if code=='JPN':
        for x in (0,1024,2048):
            for i in range(7):
                r=310-i*26
                d.arc((x-r,980-r,x+r,980+r),180,360,shadow,9)
        for x in (490,546):
            piping(d,x,156,a,4)
    elif code=='MEX':
        for x in (0,1024):
            for j in range(5):
                for sign in (-1,1):
                    u=x+512+sign*(396-32*j)
                    d.rectangle((u-16,0,u+16,167-26*j),a if j%2==0 else t)
        pattern(jersey,code,shadow,(149,742,875,1000),96)
        pattern(jersey,code,shadow,(1173,742,1899,1000),96)
    elif code=='VEN':
        for x in (512,1536):
            for i,c in enumerate((a,base,n if not away else l)):
                y=780+36*i
                d.polygon((x-510,y-164,x,y+30,x+512,y-164,x+512,y-115,x,y+48,x-510,y-115),c)
        d.polygon((0,0,1024,0,1024,67,515,172,0,67),ink)
        d.line((0,80,515,186,1024,80),a,12)
    elif code=='DOM':
        for x in (512,1536):
            for sign in (-1,1):
                c=a if (sign<0)==(x==512) else (t if away else n)
                u=x+sign*185
                d.polygon((u,0,x+sign*512,0,x+sign*512,256,u,84),c)
                for i in range(3):
                    start=u+sign*(52*i) if x==512 else x+sign*(333+45*i)
                    d.line((start,97+28*i if x==512 else 165+24*i,start,155+28*i if x==512 else 220+24*i),c,22)
    elif code=='PUR':
        for x in (225,1823):
            for i in range(9):
                r=250+i*27
                d.arc((x-r,390-r,x+r,390+r),48 if x==225 else 108,74 if x==225 else 135,shadow,12)
        d.polygon((0,0,300,0,95,1024,0,1024),a)
        d.polygon((0,0,277,0,72,1024,0,1024),t if away else n)
        d.polygon((1748,0,1874,165,1953,1024,2048,1024,2048,0),a)
        d.polygon((1771,0,1897,165,1976,1024,2048,1024,2048,0),t if away else n)
    elif code=='USA':
        for x in (512,1536):
            for s in (-1,1):
                for i,c in enumerate((ink,a,ink)):
                    u=x+s*(298+i*44)
                    d.polygon((u,0,u+s*26,0,u+s*100,295-i*25,u+s*78,250-i*25),c)
        for j in range(3):
            d.polygon((147,519+j*39,454-j*42,488+j*39,432-j*42,519+j*39,147,536+j*39),[a,ink,t][j])
    elif code=='KOR':
        for x in (0,1024):
            for i,c in enumerate((t,shadow,a)):
                pts=[(x+u,776+53*math.sin(u*math.tau/1024)+28*i) for u in range(1025)]
                d.polygon(pts+[(u,v+36*math.sin((u-x)*math.pi/1024)) for u,v in pts[::-1]],c)
        for i in range(4):
            d.arc((120+12*i,-164,920-12*i,167-12*i),15,165,shadow,5)
    elif code=='TPE':
        for x in (0,1024):
            for i in range(13):
                u=x+i*79
                y=870-((i*31)%124)
                d.polygon((u-98,1024,u+33,y,u+135,1024),shadow)
                d.line((u-98,1024,u+33,y,u+99,y+111),t if i in (1,10) else base,7)
        for x in (0,1024,2048):
            d.polygon((x-223,0,x+223,0,x+60,240,x-60,240),t)
    elif code=='NED':
        for x in (0,1024):
            for j in range(16):
                u=x+j*64
                h=(j*67)%132
                d.polygon((u,1024,u,834-h,u+13,834-h,u+13,819-h,u+25,819-h,u+25,803-h,u+39,803-h,u+39,819-h,u+51,819-h,u+51,834-h,u+64,834-h,u+64,1024),shadow)
        for x in (488,547):
            piping(d,x,149,ink,6)
    elif code=='ITA':
        for x in (0,1024,2048):
            for i,c in enumerate((a,white,t)):
                for s in (-1,1):
                    d.line((x+s*(24+18*i),0,x+s*(129+18*i),475,x+s*(38+18*i),1024),c,16)
        for x in (512,1536):
            d.arc((x-280,-226,x+280,192),15,165,shadow,16)
    elif code=='CAN':
        for x in (512,1536):
            d.polygon((x-512,0,x+512,0,x+512,236,x+350,106,x+350,168,x+193,69,x+193,99,x-193,99,x-193,69,x-350,168,x-350,106,x-512,236),a)
        for x in (0,1024,2048):
            d.polygon((x-258,617,x,787,x+258,617,x+116,877,x-116,877),shadow)
    elif code=='AUS':
        for x in (0,1024,2048):
            for i in range(16):
                y=74+i*61
                r=30-abs(i-8)*2
                for s in (-1,1):
                    u=x+s*(105+51*math.sin(i*.8))
                    d.ellipse((u-r,y-r,u+r,y+r),shadow)
        end,start,mid=tune or (474,562,349)
        d.line((end-287,mid+97,end,mid+97),ink,8)
        d.line((start,mid+97,start+291,mid+97),ink,8)
    elif code=='PAN':
        for x in (0,1024):
            for i,c in enumerate((a,t)):
                u=x+(0 if (i==0)==(x==0) else 1024)
                s=1 if u==x else -1
                d.polygon((u,0,u+308*s,0,u+308*s,139,u+152*s,139,u+152*s,199,u,199),c)
                d.line((u+334*s,0,u+334*s,162,u+178*s,162,u+178*s,224,u,224),ink,7)
        for i in range(2):
            piping(d,487+i*61,157,[a,t][i],6)
    elif code=='COL':
        for x in (0,1024):
            for i in range(15):
                u=x+64*i
                d.polygon((x+512,1018,u,702+110*math.sin(i*.48),u+49,702+110*math.sin(i*.48)),shadow)
        for x in (0,1024,2048):
            for i,c in enumerate((ink,a)):
                span=285-64*i+(40 if not away else 0)
                d.polygon((x-span,0,x+span,0,x,288-(25 if not away else 70)*i),c)
    elif code=='ISR':
        for x in (0,1024):
            for i,c in enumerate((t,ink)):
                y=722+i*50
                d.line((x,y+92,x+322,y+92,x+398,y,x+626,y,x+702,y+92,x+1024,y+92),c,27)
    # Neck binding follows the V and the shallower back curve.
    for w,c in ((34,trim),(20,n if not away else edge)):
        d.line([(370,0),(392,80),(447,122),(518,165),(586,123),(636,83),(656,0)],c,w,joint='curve')
        d.line([(1350,0),(1430,48),(1536,62),(1642,48),(1722,0)],c,w,joint='curve')
    if code not in ('CAN','VEN'):
        apply(jersey,mark(base),1536,124,85)
    # Split the lettering before it reaches either side of the placket.
    if code in SPLITS:
        left,right=SPLITS[code]
        h={'JPN':156,'DOM':150,'NED':124,'ISR':147,'AUS':117,'VEN':112}.get(code,135)
        rise={'MEX':26,'VEN':28,'KOR':18,'COL':24,'ITA':13}.get(code,0)
        arch=24 if code in ('CAN','DOM','AUS','ISR') else 0
        if tune and code=="ISR": arch=8
        widths=(294,294)
        if code in ('JPN','KOR'):
            widths=(169,276)
            apply(jersey,mark(base),229,347,96)
        if code=='VEN':
            widths=(263,289)
        if code in ('ITA','ISR','MEX','CAN','PAN'):
            widths=(277,277)
        if code=='AUS':
            widths=(272,285)
        for i,(label,w) in enumerate(zip((left,right),widths)):
            end,start,mid=tune or (474,562,364 if code=="PAN" else 349)
            x=(end-w/2 if i==0 else start+w/2)
            y=mid+(.58-i)*rise
            color=ink
            if code in ('DOM','PAN') and i==0:
                color=a if not away else white
            if code=='DOM' and i and away:
                color=mix(t,white,.32)
            rim={'MEX':t,'VEN':white if not away else a,'ITA':white if not away else n,
                 'COL':white if not away else a,'CAN':t,'NED':edge if not away else n}.get(code,color)
            chest(label,x,y,w,h,color,rim,slant,rise+(1-2*i)*arch)
        if code in ('MEX','VEN','ITA','COL'):
            for x in (187+end-474,563+start-562):
                w=283
                y=469+(mid-349)-(0 if x<512 else 2*rise)
                if tune:
                    # Maintain the same inclination through the gap instead
                    # of letting the right stroke ride up into the letters.
                    y=mid+111-(0 if x<512 else rise+5)
                d.polygon((x,y,x+w,y-rise,x+w,y-rise+7,x,y+18),a)
                if code=='ITA':
                    d.line((x,y+26,x+w,y-rise+26),t,6)
        if code=='ISR':
            for x in (end-277,start):
                d.line((x,(mid+96 if tune else 455),x+277,(mid+96 if tune else 455)),t,12)
                d.line((x,(mid+116 if tune else 478),x+277,(mid+116 if tune else 478)),ink,6)
    elif code=='PUR':
        apply(jersey,mark(base),365,344,202)
        word(jersey,'PUERTO',705,270,278,81,ink,ink,14,16)
        word(jersey,'RICO',705,396,267,116,ink,a,14,16)
    elif code=='USA':
        word(jersey,'USA',337,359,267,162,ink,a)
        apply(jersey,mark(base),700,346,209)
    elif code=='TPE':
        apply(jersey,mark(base),336,350,259)
        word(jersey,'CHINESE',714,262,286,79,ink,ink,16)
        word(jersey,'TAIPEI',714,383,276,104,ink,ink,16)
        d.polygon((565,458,846,458,834,474,554,474),a)
    rim = a if code in ('JPN','VEN','USA','TPE','COL','CAN') else (edge if not away else n)
    if rim==ink:
        rim=trim
    if code=='COL' and away:
        rim=n
    atlas=sheet(ink,rim,slant)

    sleeves=Image.new('RGB',(1024,1024),base)
    sd=ImageDraw.Draw(sleeves)
    shield=Image.open(next((ROOT/'kit/shields').glob('*-'+code+'-512.png')))
    shield=shield.crop(shield.getbbox())
    for side in (0,1):
        y=364*side
        cloth={'MEX':n,'VEN':ink,'DOM':a if side==0 else (t if away else n),
               'PUR':a,'USA':n,'KOR':base,'TPE':n,'NED':base,
               'ITA':base,'CAN':a,'AUS':n,'PAN':base,'COL':n,'ISR':base}.get(code,base)
        sd.rectangle((0,y,1023,y+363),cloth)
        if code not in ('JPN','PAN','ITA'):
            contrast = white if cloth in (n,a) else n
            pattern(sleeves,code,mix(cloth,contrast,.125),(0,y,1024,y+363),86)
        stripe=[trim,edge,n] if cloth!=n else [edge,trim,edge]
        if code=='ITA':
            stripe=[a,white,t]
        if code=='JPN':
            stripe=[a,base,a] if code=='VEN' else [a,l,a]
        if code=='AUS':
            stripe=[l,t,l]
        if code=='ISR':
            stripe=[t,base,ink]
        if code=='PAN':
            stripe=[a if side==0 else t,ink,a if side==0 else t]
        if code=='NED':
            stripe=[ink,white,ink]
        if code=='CAN':
            stripe=[n,l,n]
        if code=='VEN' or code=='COL':
            stripe=[a,base,a] if code=='VEN' else [a,l,a]
        for i,c in enumerate(stripe):
            start,end=((290,298),(308,323),(331,363))[i]
            if code=='ISR':
                start,end=((260,283),(284,300),(301,363))[i]
            if code=='COL' and not away:
                start,end=((260,282),(283,306),(307,363))[i]
            sd.rectangle((0,y+start,1023,y+end),c)
        apply(sleeves,shield,486 if side==0 else 242,y+157,169)
    pants=Image.new('RGB',(2048,2048),p if away else ('#fff9ee' if code in ('AUS','VEN','NED','COL') else l))
    pd=ImageDraw.Draw(pants)
    for x in (526,1521):
        w=36 if code in ('DOM','CAN','NED','VEN','MEX','PUR') else 22
        pd.rectangle((x-w,154,x+w,2047),n)
        pd.rectangle((x-w+6,154,x+w-6,2047),l if code in ('NED','AUS','VEN','COL') else trim)
        if code in ('ITA','MEX'):
            pd.rectangle((x,154,x+w,2047),t if code=='ITA' else a)
            pd.rectangle((x-6,154,x+6,2047),white)
        elif code in ('CAN','DOM','KOR','JPN','PUR','PAN','USA'):
            pd.rectangle((x-6,154,x+6,2047),edge)
        if code in ('NED','DOM','AUS','TPE'):
            for y in range(253,2048,110):
                pd.polygon((x-w,y,x+w,y-22,x+w,y+3,x-w,y+25),n)
    pd.rectangle((0,0,2047,154),capbase)
    for y in (13,138):
        pd.line((0,y,2047,y),mix(capbase,white,.23),3)
    cap=Image.new('RGB',(1024,1024),capbase)
    cd=ImageDraw.Draw(cap)
    cd.rectangle((0,810,1023,1023),brim)
    if code in ('USA','NED','ISR','PAN','TPE','ITA','AUS'):
        cd.rectangle((0,781,1023,797),l if capbase==n else white)
    if code in ('JPN','MEX','CAN','PUR','COL','KOR','DOM','VEN'):
        cd.rectangle((0,793,1023,804),brim)
    apply(cap,symbol,307,653,219)
    maps={'jersey':jersey,'sleeves':sleeves,'pants':pants,'cap':cap,'letters':atlas}
    for key,x,y in [('helmet',292,215),('helmet2',536,144)]:
        helmet=Image.new('RGB',(1024,1024),capbase)
        apply(helmet,symbol,x,y,164)
        maps[key]=helmet
    sock=Image.new('RGB',(512,512),capbase)
    sd=ImageDraw.Draw(sock)
    for y,h,c in ((62,10,edge),(85,36,brim if brim!=capbase else trim),(136,9,edge)):
        sd.rectangle((0,y,511,y+h),c)
    apply(sock,symbol,256,221,116)
    maps['socks']=sock
    stirrup=sock.copy()
    sd=ImageDraw.Draw(stirrup)
    sd.ellipse((-66,307,578,804),white)
    sd.rectangle((0,472,511,511),capbase)
    maps['socks_stirrup']=stirrup
    return maps


def generate(codes):
    for code in codes:
        for away in (False, True):
            folder=ROOT/'designs'/code/('AWAY' if away else 'HOME')
            folder.mkdir(parents=True,exist_ok=True)
            for panel,im in make(code,away).items():
                im.save(folder/(panel+'.png'))
        print(code,flush=True)


if __name__=='__main__':
    import sys
    generate(sys.argv[1:] or TEAMS)
