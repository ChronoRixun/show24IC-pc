"""Field studies. One palette and a small geometric device for each team."""
from PIL import Image, ImageDraw, ImageColor
import math

# Light cloth, deep cloth, accent, secondary, road trousers, slant
TEAMS = {
 'JPN':('Japan','fff9ef','171e37','df143e','acb7d0','cbd0dc',0),
 'MEX':('Mexico','fff3d6','005340','d92b3b','e8b956','d6cdb3',12),
 'VEN':('Venezuela','ffce37','163781','cf153c','fff7da','c1cdea',18),
 'DOM':('Dominican Republic','f7f8ff','172e72','ec283f','6499ee','c2cce7',0),
 'PUR':('Puerto Rico','effaff','bb103b','0051af','84d7ff','b5d7ef',14),
 'USA':('USA','f7efe1','102e49','cb374c','9dc6d5','b4c3cd',0),
 'KOR':('Korea','fcfcff','102458','f43247','147bdf','c3cdea',20),
 'TPE':('Chinese Taipei','e4f4ff','1a4097','fe3c5a','68ccff','bacceb',16),
 'NED':('Netherlands','ff842e','171d33','ff641e','fcf2dc','b2b2c1',0),
 'ITA':('Italy','faf9ef','0955ae','00875d','e73a46','b7cde1',12),
 'CAN':('Canada','fff8ee','b51032','39172a','f54951','d0c3c6',0),
 'AUS':('Australia','ffda53','004839','ea9d1c','8bb66d','d5d1ad',10),
 'PAN':('Panama','fffaf4','0b3b84','e12337','55c6de','bed2e2',0),
 'COL':('Colombia','ffdc29','132e69','eb2140','ff9727','bbcae1',16),
 'ISR':('Israel','f6fcff','104bb7','112c63','69c9fe','bfdaed',0),
}
WHITE = '#fffaf0'


def mix(a, b, fraction):
    return tuple(round(x+(y-x)*fraction) for x,y in zip(ImageColor.getrgb(a),ImageColor.getrgb(b)))


def device(code, main, bright, detail):
    im = Image.new("RGBA",(600,600))
    d = ImageDraw.Draw(im)
    def poly(c,*pts):
        d.polygon([int(3*x) for x in pts], c)
    def ring(c,x,y,r):
        d.ellipse(((x-r)*3,(y-r)*3,(x+r)*3,(y+r)*3),c)
    def line(c,w,*pts):
        d.line([round(3*x) for x in pts],c,w*3,joint='curve')
    blank = (0,0,0,0)
    m,b,t = main,bright,detail
    if code=='JPN':
        # A low bank of cloud cuts the foot of the sun.
        ring(m,114,94,78)
        ring(b,114,94,66)
        d.rectangle((0,337,600,600),blank)
        for x,y,w in ((4,125,104),(121,125,47),(45,157,79)):
            d.rounded_rectangle((x*3,y*3,(x+w)*3,(y+21)*3),31,m)
    elif code=='MEX':
        # A terraced diamond, with paired shuttles on either side.
        for j in range(2):
            poly(m,100,6,124,6,124,27,144,27,144,48,166,48,166,69,144,69,144,87,
                 125,87,125,66,104,66,104,46,96,46,96,66,75,66,75,87,56,87,
                 56,69,34,69,34,48,56,48,56,27,76,27,76,6)
            poly(b,5,100,27,76,49,100,27,124)
            im=im.transpose(Image.Transpose.ROTATE_180)
            d=ImageDraw.Draw(im)
        poly(t,100,70,129,100,100,130,71,100)
    elif code=='VEN':
        # Three branches of a river leave the same bend.
        for i,c in enumerate((m,t,b)):
            pts=[]
            for j in range(81):
                u=j/80
                x=14+173*u
                y=30+128*u+43*math.sin(math.pi*u)*(i-1)-42*math.sin(math.pi*u)
                pts.append((x,y))
            band=pts+[(x-12,y+18) for x,y in reversed(pts)]
            poly(c,*(n for p in band for n in p))
        ring(m,149,44,24)
    elif code=='DOM':
        for i,(x,y) in enumerate(((16,61),(60,19),(104,49),(148,27))):
            poly([m,b,m,t][i],x,y+20,x+34,y,x+34,y+105,x,y+125)
    elif code=='PUR':
        # A single drop and the ripples it throws.
        for x,y,rx,ry,c in ((100,136,96,49,m),(100,136,75,31,blank),
                            (100,136,55,17,t)):
            d.ellipse(((x-rx)*3,(y-ry)*3,(x+rx)*3,(y+ry)*3),c)
        ring(blank,100,73,46)
        ring(m,100,69,33)
        poly(m,67,69,73,48,100,5,127,48,133,69)
        ring(b,100,71,15)
    elif code=='USA':
        for i,c in enumerate((m,t,b)):
            y=23+i*54
            x=10+16*i
            poly(c,x,y+14,183-7*i,y,155-7*i,y+36,x,y+42,x+17,y+28)
        poly(m,13,109,31,125,13,141)
        poly(b,28,156,46,172,28,188)
    elif code=='KOR':
        # Folded wrapping cloth.
        poly(m,6,79,49,24,111,25,49,125)
        poly(b,65,133,131,24,177,80,119,174)
        poly(t,8,107,95,177,49,177)
        poly(m,139,174,189,95,189,144)
    elif code=='TPE':
        # A ridge seen through a faceted window.
        poly(t,5,108,49,51,116,13,191,87,151,70,128,88,94,50,57,94,43,84)
        poly(m,9,126,57,112,93,73,123,112,152,91,194,111,142,133,
             114,123,69,153)
        poly(b,82,164,117,138,146,147,179,134,118,189)
    elif code=='NED':
        # A terraced canal skyline reflected in broken strips.
        poly(m,9,106,9,66,25,66,25,45,43,45,43,26,66,26,66,45,84,45,84,106)
        poly(b,98,106,98,56,111,56,111,34,125,34,125,13,146,13,
             146,34,160,34,160,56,174,56,174,106)
        poly(m,7,121,193,121,172,142,24,142)
        poly(b,49,155,156,155,132,177,30,177)
    elif code=='ITA':
        for i,c in enumerate((b,b,m,t,t)):
            a=(i-2)*.57
            def p(r,da):
                return (100+r*math.sin(a+da),136-r*math.cos(a+da))
            poly(c,*p(24,-.18),*p(93,-.23),*p(101,0),*p(93,.23),*p(24,.18))
        ring(m,100,139,16)
        line(m,10,53,169,147,169)
    elif code=='CAN':
        poly(m,5,50,49,76,49,44,94,85,94,176,62,146,62,119,26,101)
        poly(m,195,50,151,76,151,44,106,85,106,176,138,146,138,119,174,101)
        poly(b,100,12,123,40,100,75,77,40)
    elif code=='AUS':
        poly(m,21,183,76,82,110,53,37,181)
        poly(t,40,157,89,119,181,106,140,141)
        for x,y,r in ((48,66,25),(94,30,21),(152,42,27),(126,87,16)):
            ring(m,x,y,r)
    elif code=='PAN':
        # A split rainforest leaf with staggered cuts along the edges.
        poly(m,26,153,18,115,24,85,45,99,35,65,65,40,94,67,87,30,128,17,182,14)
        poly(t,43,164,182,32,177,83,132,95,163,108,137,142,90,136,107,158,78,174)
        poly(b,8,175,42,150,57,164,24,189)
    elif code=='COL':
        for i in range(8):
            a=i*math.pi/4
            def p(r,da):
                return (100+r*math.sin(a+da),100-r*math.cos(a+da))
            poly((m,m,t,b)[i%4],*p(24,0),*p(65,-.29),*p(91,0),*p(65,.29))
        ring(m,100,100,14)
    elif code=='ISR':
        for i,c in enumerate((m,t,m)):
            y=28+i*44
            line(c,21,18,y+36,67,y+36,99,y,182,y)
    return im


def apply(im, stamp, x, y, w, h=None):
    a = stamp.resize((w,h or w),Image.Resampling.LANCZOS)
    im.paste(a,(int(x-w/2),int(y-(h or w)/2)),a)
