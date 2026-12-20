#!/usr/bin/env python3
"""World's worst guard dog: the snack heist (iteration).

Pure-Python (stdlib only) scanline rasteriser, 2x supersampled.
Wordless scene: the guard dog lies belly-up as a proud bridge over
the kitchen laser alarm, paws in the air, tongue out, star badge on
its collar, hearts floating, while the masked raccoon tiptoes across
its belly carrying a huge cookie and a loot sack stuffed with
cookies, sandwich and sausage. Fridge stands open, cookie jar raided
on the counter. Writes /output/entry.png.
"""
import math, os, random, struct, zlib
S=2; W=H=1024; CW,CH=W*S,H*S
px=bytearray(CW*CH*3)
def C(h): return bytes((int(h[1:3],16),int(h[3:5],16),int(h[5:7],16)))
def mix(a,b,t): return bytes(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def span(y,x0,x1,col):
    y=int(y)
    if y<0 or y>=CH: return
    x0,x1=max(0,int(x0)),min(CW-1,int(x1))
    if x1<x0: return
    i=(y*CW+x0)*3; px[i:i+(x1-x0+1)*3]=col*(x1-x0+1)
def rect(x,y,w,h,col):
    for yy in range(int(y*S),int((y+h)*S)): span(yy,x*S,(x+w)*S-1,col)
def ellipse(cx,cy,rx,ry,col):
    for yy in range(int((cy-ry)*S),int((cy+ry)*S)+1):
        t=(yy/S-cy)/ry
        if abs(t)>=1: continue
        dx=rx*math.sqrt(1-t*t); span(yy,(cx-dx)*S,(cx+dx)*S,col)
def circle(cx,cy,r,col): ellipse(cx,cy,r,r,col)
def ring(cx,cy,rx,ry,w,col,a0=0,a1=360):
    steps=max(24,int(max(rx,ry)*2))
    for i in range(steps+1):
        a=math.radians(a0+(a1-a0)*i/steps)
        circle(cx+rx*math.cos(a),cy+ry*math.sin(a),w/2,col)
def poly(pts,col):
    ys=[p[1] for p in pts]
    for yy in range(int(min(ys)*S),int(max(ys)*S)+1):
        y=yy/S; xs=[]
        for i in range(len(pts)):
            x1,y1=pts[i]; x2,y2=pts[(i+1)%len(pts)]
            if (y1<=y<y2) or (y2<=y<y1): xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0,len(xs)-1,2): span(yy,xs[i]*S,xs[i+1]*S,col)
def line(x1,y1,x2,y2,w,col):
    d=max(abs(x2-x1),abs(y2-y1)); n=max(2,int(d*2))
    for i in range(n+1): circle(x1+(x2-x1)*i/n,y1+(y2-y1)*i/n,w/2,col)
def curve(pts,w,col):
    # Catmull-Rom through pts
    p=[pts[0]]+list(pts)+[pts[-1]]
    for i in range(1,len(p)-2):
        for j in range(21):
            t=j/20; t2,t3=t*t,t*t*t
            x=0.5*((2*p[i][0])+(-p[i-1][0]+p[i+1][0])*t+(2*p[i-1][0]-5*p[i][0]+4*p[i+1][0]-p[i+2][0])*t2+(-p[i-1][0]+3*p[i][0]-3*p[i+1][0]+p[i+2][0])*t3)
            y=0.5*((2*p[i][1])+(-p[i-1][1]+p[i+1][1])*t+(2*p[i-1][1]-5*p[i][1]+4*p[i+1][1]-p[i+2][1])*t2+(-p[i-1][1]+3*p[i][1]-3*p[i+1][1]+p[i+2][1])*t3)
            circle(x,y,w/2,col)
def rrect(x,y,w,h,r,col):
    rect(x+r,y,w-2*r,h,col); rect(x,y+r,w,h-2*r,col)
    for cx,cy in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]: circle(cx,cy,r,col)
def grad(top,bot):
    for yy in range(CH):
        t=yy/CH; span(yy,0,CW-1,mix(top,bot,t))
def star(cx,cy,r,col):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    poly(pts,col)
def heart(cx,cy,r,col):
    circle(cx-r*0.5,cy-r*0.25,r*0.55,col); circle(cx+r*0.5,cy-r*0.25,r*0.55,col)
    poly([(cx-r,cy),(cx+r,cy),(cx,cy+r*1.25)],col)
FONT={
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00110 01000 10000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
'?':"01110 10001 00001 00010 00100 00000 00100",'!':"00100 00100 00100 00100 00100 00000 00100",
'.':"00000 00000 00000 00000 00000 00000 00100",'-':"00000 00000 00000 01110 00000 00000 00000",
' ': "00000 00000 00000 00000 00000 00000 00000",'*':"00000 10101 01110 10101 00000 00000 00000",
'#':"01010 01010 11111 01010 11111 01010 01010",'@':"01110 10001 10111 10101 10000 10001 01110"}
def text(x,y,s,scale,col,spacing=None):
    sp=spacing if spacing is not None else scale*1.6
    cx=x
    for ch in s.upper():
        g=FONT.get(ch,FONT[' ']).split()
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='1': rect(cx+c*scale,y+r*scale,scale*0.92,scale*0.92,col)
        cx+=5*scale+sp
    return cx
def textw(s,scale,spacing=None):
    sp=spacing if spacing is not None else scale*1.6
    return len(s)*(5*scale+sp)-sp
def save(path="/output/entry.png"):
    out=bytearray()
    for y in range(H):
        out.append(0)
        for x in range(W):
            r=g=b=0
            for dy in range(S):
                base=((y*S+dy)*CW+x*S)*3
                for dx in range(S):
                    i=base+dx*3; r+=px[i]; g+=px[i+1]; b+=px[i+2]
            n=S*S; out+=bytes((r//n,g//n,b//n))
    def chunk(t,d):
        c=struct.pack(">I",len(d))+t+d
        return c+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(bytes(out),9))+chunk(b"IEND",b"")
    try:
        os.makedirs(os.path.dirname(path) or ".",exist_ok=True); open(path,"wb").write(png)
    except OSError:
        os.makedirs("output",exist_ok=True); open("output/entry.png","wb").write(png); path="output/entry.png"
    print(len(png),path)
    return png
INK=C("#2b2118"); GOLD=C("#e8a54b"); GOLD_D=C("#c47f2e"); CREAM=C("#fff1d6")
BROWN=C("#8a5a33"); GREY=C("#7d8794"); GREY_D=C("#525c68"); WHITE=C("#ffffff")
RED=C("#e23b3b"); PINK=C("#ff9eb5"); TEAL=C("#2a9d8f"); COOKIE=C("#c98a4b"); CHOC=C("#5a3420")
random.seed(5)
grad(C("#2e3a5c"),C("#54688f"))
# wall tiles
for x in range(0,1025,128): rect(x,0,4,700,C("#46587c"))
for y in range(0,701,128): rect(0,y,1024,4,C("#46587c"))
# window with moon top-left
rrect(48,44,220,240,14,BROWN); rrect(64,60,188,208,10,C("#16264d"))
rect(152,60,10,208,BROWN)
circle(206,116,34,C("#ffe9a8")); circle(192,106,30,C("#16264d"))
for (x,y) in [(92,96),(112,180),(88,232),(228,200)]: star(x,y,11,C("#ffe9a8"))
# floor
rect(0,700,1024,324,C("#9a6a44"))
for x in range(-200,1200,180): line(x,1024,x+220,700,6,C("#7d5433"))
rect(0,700,1024,14,C("#b58254"))
# fridge left, door open glowing
rrect(36,300,196,420,18,C("#dfe7ee")); ring(232,510,10,210,10,INK)
rrect(56,330,156,170,10,C("#fff3c4")); rrect(56,516,156,184,10,C("#ffeec0"))
for y in (404,478,588,650): rect(56,y,156,8,C("#d9c48f"))
# food in fridge: cake, cheese, milk, sausage
rrect(76,448,76,52,8,PINK); ellipse(114,448,38,13,WHITE); circle(114,430,13,RED)
poly([(150,584),(206,584),(206,540)],C("#ffd93c")); circle(188,568,8,C("#e0aa2e")); circle(168,578,6,C("#e0aa2e"))
rrect(76,610,44,76,7,WHITE); rrect(84,592,28,20,5,RED)
curve([(150,640),(176,622),(200,640)],20,C("#b5523c"))
# open door panel angled
poly([(232,318),(330,372),(330,760),(232,712)],C("#c9d6e2"))
poly([(248,352),(314,392),(314,724),(248,686)],C("#eef4fa"))
for y in (470,580):
    line(256,y,308,y+22,8,C("#b9c9d8"))
circle(282,430,20,C("#ffd93c")); circle(282,540,20,PINK); circle(282,650,20,TEAL)
# counter right with cabinets
rrect(700,470,324,44,10,BROWN)
rect(716,514,292,220,TEAL)
for x in (812,908): rect(x,514,8,220,C("#1f7a6e"))
rect(716,618,292,8,C("#1f7a6e"))
for x in (748,844,940): rrect(x,556,44,12,6,C("#ffd93c")); rrect(x,660,44,12,6,C("#ffd93c"))
# cookie jar tipped on counter, cookies spilling
rrect(838,332,132,140,20,C("#cfe8f5")); ring(904,402,66,70,8,INK)
ellipse(904,332,66,20,C("#e8f6fd")); ring(904,332,66,20,7,INK)
ellipse(904,318,44,15,GOLD_D)
for (x,y,r) in [(876,398,30),(930,428,32),(906,368,25)]:
    circle(x,y,r,COOKIE); ring(x,y,r,r,6,CHOC)
    for dx,dy in [(-12,-8),(10,4),(-2,14)]: circle(x+dx,y+dy,5,CHOC)
# spilled cookies on counter + floor trail
for (x,y,r) in [(726,458,26),(664,486,24),(604,540,22),(548,612,20)]:
    circle(x,y,r,COOKIE); ring(x,y,r,r,6,CHOC)
    for dx,dy in [(-9,-6),(8,6),(0,-14)]: circle(x+dx,y+dy,4.5,CHOC)
# hanging lamp
line(560,0,560,86,8,INK); poly([(492,150),(628,150),(584,82),(536,82)],C("#ffd93c")); ring(560,150,68,14,7,INK)
circle(560,162,17,C("#fff3c4"))
poly([(500,160),(620,160),(760,700),(360,700)],mix(C("#54688f"),C("#ffe9a8"),0.10))
# ---- dog bridge, belly up ----
ellipse(560,920,330,40,C("#7d5433"))
circle(180,950,6,C("#7d5433")); circle(930,960,6,C("#7d5433"))
# tail wagging right
curve([(828,742),(922,700),(958,616)],52,GOLD_D); curve([(828,742),(922,700),(958,616)],38,GOLD)
ring(958,616,58,58,9,GOLD,300,400)
# body horizontal
ellipse(566,742,300,128,GOLD); ring(566,742,300,128,10,INK)
ellipse(566,706,218,86,CREAM)
# legs in air (four paws up, useless guard)
for (x,y,dx) in [(372,640,-30),(478,612,-12),(664,612,14),(772,644,34)]:
    curve([(x,y+70),(x+dx//2,y+26),(x+dx,y)],54,GOLD_D)
    curve([(x,y+70),(x+dx//2,y+26),(x+dx,y)],40,GOLD)
    ellipse(x+dx,y-8,40,32,CREAM); ring(x+dx,y-8,40,32,8,INK)
    for tdx in (-18,0,18): circle(x+dx+tdx,y-30,10,PINK)
    ellipse(x+dx,y-2,17,13,PINK)
# head left, proud, tongue out, looking at viewer
ellipse(272,668,62,98,BROWN)   # ear back
circle(334,656,116,GOLD); ring(334,656,116,116,10,INK)
ellipse(240,692,54,96,BROWN); ring(240,692,54,96,8,INK)
ellipse(334,712,76,54,CREAM)
ellipse(334,682,33,24,INK); circle(322,672,10,WHITE)
# happy closed-proud eyes + brows
ring(286,626,30,22,10,INK,200,340); ring(384,626,30,22,10,INK,200,340)
line(256,582,310,570,11,INK); line(360,570,414,582,11,INK)
# grin + tongue lolling
curve([(286,726),(334,754),(384,726)],9,INK)
ellipse(360,770,29,42,PINK); ring(360,770,29,42,7,INK); line(360,742,360,800,6,C("#e56b8c"))
ellipse(250,682,30,19,mix(GOLD,PINK,0.6)); ellipse(422,682,30,19,mix(GOLD,PINK,0.6))
# guard collar + star badge (very official)
curve([(268,756),(334,786),(404,752)],24,RED)
star(338,800,30,C("#ffd93c")); ring(338,800,30,30,5,GOLD_D)

# laser alarm beams in foreground, dog bridge floats over them
for x in (252,828):
    rrect(x,884,48,68,9,GREY_D); circle(x+24,908,14,RED); ring(x+24,908,14,14,5,INK)
for (y1,y2) in [(892,944),(918,918),(944,892)]:
    line(300,y1,828,y2,8,RED); line(300,y1,828,y2,3,C("#ffb3b3"))
# hearts: dog adores the thief
heart(212,520,26,PINK); heart(286,470,20,PINK); heart(150,600,18,PINK)
# ---- raccoon tiptoeing across belly with loot sack ----
# tail striped behind
curve([(648,520),(740,540),(776,470)],46,GREY_D); curve([(648,520),(740,540),(776,470)],34,GREY)
for (x,y) in [(706,536),(748,512),(770,478)]:
    line(x-14,y-16,x+14,y+16,15,INK)
# legs tiptoe on belly
curve([(560,560),(548,616),(532,648)],40,GREY_D); curve([(560,560),(548,616),(532,648)],29,GREY)
ellipse(526,654,30,17,INK)
curve([(616,560),(640,606),(676,622)],40,GREY_D); curve([(616,560),(640,606),(676,622)],29,GREY)
ellipse(686,626,30,17,INK)
ring(526,654,52,34,7,GOLD,180,300)
# body
ellipse(588,486,92,104,GREY); ring(588,486,92,104,9,INK)
ellipse(588,516,56,70,WHITE)
# loot sack over shoulder, cookies poking out
ellipse(700,420,86,96,C("#a9805a")); ring(700,420,86,96,9,INK)
curve([(648,352),(700,326),(752,352)],22,BROWN)
for (x,y,r) in [(664,338,27),(714,322,30),(752,348,24)]:
    circle(x,y,r,COOKIE); ring(x,y,r,r,6,CHOC)
    for dx,dy in [(-9,-6),(8,6)]: circle(x+dx,y+dy,4.5,CHOC)
# sandwich + sausage poking from sack
poly([(620,360),(668,330),(676,378)],CREAM); poly([(620,360),(668,330),(640,382)],C("#7bc47f"))
curve([(756,392),(796,362),(822,380)],22,C("#b5523c"))
# arm holding sack strap + arm with huge cookie
curve([(640,452),(676,404),(664,366)],38,GREY_D); curve([(640,452),(676,404),(664,366)],27,GREY)
circle(662,360,24,GREY_D)
curve([(522,470),(462,500),(428,470)],38,GREY_D); curve([(522,470),(462,500),(428,470)],27,GREY)
circle(404,452,52,COOKIE); ring(404,452,52,52,8,CHOC)
for dx,dy in [(-20,-14),(16,-20),(4,16),(-26,18),(26,10)]: circle(404+dx,452+dy,7,CHOC)
circle(430,472,24,GREY_D)
# head with mask, pleased grin, ears
poly([(516,352),(500,282),(562,322)],GREY_D); poly([(524,338),(516,302),(550,326)],PINK)
poly([(640,352),(656,282),(594,322)],GREY_D); poly([(632,338),(640,302),(606,326)],PINK)
circle(578,386,86,GREY); ring(578,386,86,86,9,INK)
ellipse(578,430,52,38,WHITE)
# mask band
ellipse(578,378,84,40,INK)
circle(546,378,21,WHITE); circle(610,378,21,WHITE)
circle(546,380,11,INK); circle(610,380,11,INK)
circle(542,374,4,WHITE); circle(606,374,4,WHITE)
ellipse(578,424,19,14,INK)
curve([(546,452),(578,472),(612,452)],9,INK)
poly([(566,462),(590,462),(578,486)],WHITE)
ellipse(512,430,24,15,mix(GREY,PINK,0.6)); ellipse(644,430,24,15,mix(GREY,PINK,0.6))
# sparkles of triumph
for (x,y,r) in [(452,330,16),(760,250,18),(330,410,13)]:
    star(x,y,r,C("#ffd93c"))
heart(700,190,18,PINK)
if __name__=="__main__":
    save()
