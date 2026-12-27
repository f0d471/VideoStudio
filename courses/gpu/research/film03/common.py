from PIL import Image, ImageDraw, ImageFont,ImageColor
import math,random,functools,json
from pathlib import Path
from math import sin,cos,pi
cache=functools.lru_cache
out=Path('../../../../out/gpu/research/round3')
ink='#152942';paper='#f3f6f1';blue='#10689b';red='#bc4027';jade='#007666';grey='#566e80';gold='#ffb625';white='#fff8dc'
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def mix(x,y,t):return x+(y-x)*t
@cache(100)
def font(size,style):
 return ImageFont.truetype('C:/Windows/Fonts/'+['msyh.ttc','msyhbd.ttc','consolab.ttf','georgia.ttf'][style],size)
def label(im,x,y,s,size=50,c=ink,style=1,limit=1810):
 s=str(s);d=ImageDraw.Draw(im);size=int(size)
 while True:
  f=font(size,style);a,b,u,v=d.textbbox((0,0),s,font=f)
  if u-a<=limit:break
  size-=2
 assert size>=20 and x-(u-a)/2>=-2 and x+(u-a)/2<=1922,(x,s,size)
 d.text((round(x-(a+u)/2),round(y-(v+b)/2)),s,font=f,fill=c)
def arrow(d,x,y,X,Y,c,w=6):
 a=math.atan2(Y-y,X-x)
 d.line((x,y,X,Y),c,w)
 d.polygon([(X,Y)]+[(X-4*w*cos(a+j),Y-4*w*sin(a+j)) for j in [-.45,.45]],c)
def ball(im,x,y,r,s,c=blue):
 d=ImageDraw.Draw(im)
 d.ellipse((x-r,y-r,x+r,y+r),c)
 label(im,x,y,s,min(r,55),white,2)
def canvas(c=paper):return Image.new('RGB',(1920,1080),c)
def gradient(w,h,stops):
 im=Image.new('RGB',(1,h));d=ImageDraw.Draw(im)
 for (a,c),(b,e) in zip(stops,stops[1:]):
  for i in range(a,b):d.point((0,i),tuple(int(mix(x,y,(i-a)/(b-a))) for x,y in zip(ImageColor.getrgb(c),ImageColor.getrgb(e))))
 return im.resize((w,h))
def caption(im,s):
 if im.getpixel((0,1050))!=ImageColor.getrgb(paper):
  im.paste(paper,(0,912,1920,1080))
 # break at sentence boundaries
 if font(44,0).getlength(s)>1720:
  cut=min(range(1,len(s)),key=lambda i:abs(i-len(s)/2)+(0 if s[i-1] in '，。？' else 15))
  for j,t in enumerate((s[:cut],s[cut:])):label(im,960,966+j*59,t,44,'#101922',0)
 else:label(im,960,993,s,44,'#101922',0)
 return im
