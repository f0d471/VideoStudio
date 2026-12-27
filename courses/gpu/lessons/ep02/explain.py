"""New shots. Coordinates use the 1920 x 912 picture area above captions."""
from world import *
import ast
import re

GREEN = "#087860"
RUST = "#ae4027"
snap = TRACE["n3_top"]
after = snap["after"]
mesh = (HERE / "../../research/film03/mesh.py").read_text(encoding="utf8")
glsl = next(node.value.args[0].value for node in ast.parse(mesh).body
            if isinstance(node, ast.Assign) and node.targets[0].id=="shader")
dirs = re.findall(r"ivec3\(-?\d,-?\d,-?\d\)", next(s for s in glsl.splitlines() if "const ivec3 dirs" in s))
assert dirs == ["ivec3(%d,%d,%d)"%tuple(p) for p in TRACE["dirs"]]
solid = glsl.split("bool solid")[1].split("}")[0].split("return ")[1].strip("; \n").split("&&")
loop = glsl[glsl.index("uint mask="):].split("}")[0].strip()
rows = re.split(r"\n\s*| (?=for\(|if\(!)|(?=mask \|=)",loop)
assert len(rows)==6 and ''.join(loop.split())==''.join(''.join(rows).split())
def table(im,values,y,active=-1,x=960,step=220):
    d=ImageDraw.Draw(im)
    for j,value in enumerate(values):
        cx=x+(j-(len(values)-1)/2)*step
        c=blue if j==active else ink
        d.rounded_rectangle((cx-step*.46,y-75,cx+step*.46,y+75),10,
                            "#d8eaf4" if j==active else "#e3eaea",c,4 if j==active else 2)
        text(im,cx,y,value,72,c,2)
        text(im,cx,y+130,j,40,blue,2)

def lists(i,t):
    im=canvas()
    a=TRACE["list_demo"]
    sample=i<3
    values=[1,8,27,65,125] if sample else list(a["before"])
    j=3 if sample else 1
    change=(i==2 and t>.48) or (i==4 and t>.64) or i>=5
    if change:values[j]=64 if sample else a["write_value"]
    text(im,960,120,"Python   ·   立方数列表" if sample else "列表下标",56)
    text(im,960,282,("cubes" if sample else "a")+" = "+str(values),60,ink,2)
    table(im,values,480,2 if i==7 else j if i in (0,1,2,4,6) else -1)
    text(im,960,760,["4 × 4 × 4 = 64","cubes[ ? ] = 64","cubes[3] = 64","a[1]","a[1] = 6","a[ ? ] = 8","a[1] = 6","a[2] = 8"][i],65,GREEN,2)
    return im

def inverse(i,t):
    im=canvas()
    text(im,960,96,"下标与坐标",54)
    u=ease(t)
    for j in range(27):
        x,y,z=CELLS3[j]
        a=160+j*61.5
        b=380+x*575+(z-1)*111
        c=436+(1-y)*100
        f=u if i==0 else 1
        # First separate rows vertically; then pull equal columns into alignment.
        h=min(1,max(0,(f-.45)/.55))
        cx=a+(b-a)*h
        cy=395+(c-395)*min(1,f/.45)
        r=28+18*h
        col=AXIS_X if j<9 else AXIS_Y if j<15 and i>=2 else AXIS_Z if j==15 and i>=3 else ink if j==16 else "#dce5e8"
        ImageDraw.Draw(im).rectangle((cx-r,cy-r,cx+r,cy+r),col)
        text(im,cx,cy,j,31+9*f,ink if col=="#dce5e8" else white,2)
    if i>0:
        for x in range(3):text(im,380+x*575,215,f"x = {x}",40,blue if x==1 else grey,2)
    text(im,960,705,["3 × 3 = 9","16 = 1 × 9 + 7","7 = 2 × 3 + 1","9 + 6 + 1","(x, y, z) = (1, 2, 1)","1 × 9 + 2 × 3 + 1 = 16"][i],66,ink,2)
    text(im,960,825,["每片 9 格","x = 1    ·    片内下标 7","y = 2    ·    z = 1","跳过一片，再跳过两排，沿排走一格","片、排、排内位置","i = x × n² + y × n + z"][i],43,blue)
    return im

def reason(i,t):
    im=canvas()
    text(im,960,115,"外露面数量",55)
    for a,r in enumerate(TRACE["same_count_diff_dir"]):
        j=r["cell"]
        cx=405+555*a
        u=ease(t) if i==3 else float(i>=4)
        cam=[(.56,.72),(.56,-.72),(-.85,.32)][a]
        obj=box(0,0,0,1,1,1,stone_color(j),63,r["mask"] if u>.05 else 0,TEAL)
        view,_=render([obj],cam[0],cam[1]*u+.19*(1-u),5,(0,0,0))
        im.paste(view.crop((710,212,1210,700)),(cx-250,212))
        text(im,cx,748,f"{j} 号     1 面",43)
        if i>=3:text(im,cx,830,["上   +y","下   −y","左   −x"][a],44,GREEN)
    return im

def directions(i,t):
    im=canvas()
    if i<5:
        j=min(5,int(t*6)) if i==1 else 3
        ob=box(0,0,0,1,1,1,"#93b7cf",63,1<<j,TEAL)
        im,m=render([ob],.68,.42,5.8,(0,0,0),center=520)
        for a,v in enumerate(DIRS):
            if i==1 and a>j:continue
            draw_3d_arrow(im,m,np.array(v)*.53,np.array(v)*1.55,GREEN if a==j else blue,6,DIR_NAMES[a],(int(v[0]*42-v[2]*44),int(-v[1]*34+v[2]*22)),34)
        text(im,1410,110,"六个方向" if i<2 else "mesh.py    ·    dirs",47)
        for a,v in enumerate(dirs):
            text(im,1410,232+a*88,f"{a}    {DIR_NAMES[a]}    "+(v if i>=2 else DIR_CN[a]),40,GREEN if j==a else ink,2,800)
        if i>=3:text(im,1410,815,"(1,1,1) + (0,1,0) = (1,2,1)",40,blue,2)
    else:
        text(im,960,120,"mesh.py    ·    solid",54)
        for a,c in enumerate(solid):
            text(im,960,286+a*109,("return " if not a else "    && ")+c+(";" if a==2 else ""),47,GREEN if (a<2 and i==7 or a==2 and i==8) else ink,2)
        text(im,960,695,["坐标 p 对应的格子有石头吗？","n = 3      hole = (1, 2, 1)","0 ≤ x < 3      0 ≤ y < 3      0 ≤ z < 3","p = (1, 2, 1)      solid(p) = false","多个空格    ·    逐格查询占用表"][i-5],51,blue)
    return im

def strip(im,y,v,focus=-1,head=False):
    for j in range(6):
        x=1350-165*j
        on=(v>>j)&1
        if head:
            text(im,x,212,DIR_CN[j]+"   "+DIR_NAMES[j],38)
            text(im,x,290,f"j = {j}",31,grey,2)
        c=GREEN if on else "#dbe5e8"
        ImageDraw.Draw(im).rounded_rectangle((x-72,y-58,x+72,y+58),9,c,gold if j==focus else c,6)
        text(im,x,y,on,68,white if on else grey,2)
    text(im,1610,y,f"= {v}",54,ink,2)

def bits(i,t):
    im=canvas()
    j=[3,3,min(5,int(t*6)),5,min(3,int(t*6+.001)),2,0,3][i]
    v=1<<j
    text(im,960,93,["二进制位","位掩码","左移","位权","13 号   ·   顶面","10 号   ·   底面","4 号   ·   左面","朝向与掩码"][i],55)
    strip(im,440,v,j,True)
    if i==4 and j<3:
        text(im,960,860,"移动中    目标位 3",35,grey)
    if i>=2:
        for a in range(6):text(im,1350-165*a,596,1<<a,49,GREEN if a==j else grey,2)
    text(im,960,760,("0   省去        1   保留" if i<2 else f"1 << {j}   =   {v}" if i<7 else "顶面  8          底面  4          左面  1"),59,blue)
    return im

def combine(i,t):
    im=canvas()
    text(im,960,95,"17 号格   ·   按位或" if i<7 else "重复标记顶面",54)
    if i<2:
        B=[rock3(17,bits=63,hi_bits=after[17],hi_color=TEAL)]
        im,_=render(B,.7+pi*ease((i+t)/2),.48,3.8,rock3_world_center(17),center=610)
        text(im,1420,220,"17 号格",58)
        for a,j in enumerate([3,4,5]):text(im,1420,385+112*a,f"{DIR_CN[j]}面     {DIR_NAMES[j]}     位权 {1<<j}",42,GREEN)
        return im
    a,b=(8,16) if i<=4 else (24,32) if i<=6 else (8,8)
    plus=i in (7,8)
    strip(im,385,a,head=True)
    strip(im,540,b)
    text(im,306,540,"+" if plus else "|",78,blue,2)
    line(im,(260,635),(1740,635),ink,4)
    if i>=4 or (i==3 and t>.65):strip(im,747,a+b if plus else a|b)
    if i==3:
        x=1350-165*min(5,int(t*6))
        ImageDraw.Draw(im).rectangle((x-77,311,x+77,820),outline=gold,width=5)
    return im

def shader(i,t):
    im=canvas()
    text(im,960,100,"mesh.py    ·    表面掩码",51)
    focus=[0,0,2,3,4,4,5,5][i]
    for a,s in enumerate(rows):
        y=250+a*88
        if a==focus:ImageDraw.Draw(im).rounded_rectangle((110,y-36,1200,y+36),7,"#d6eee7")
        ImageDraw.Draw(im).text((160+[0,0,55,110,165,0][a],y),s,font=font(42,2),anchor="lm",fill=GREEN if a==focus else ink)
    text(im,1520,293,"空格 16" if i==7 else "坑底 13",48)
    text(im,1520,455,["mask = 0","0u","j = 0 ... 5","!solid(p + dirs[3])","1u << 3","0 | 8","masks[13]","masks[16]"][i],43,blue,2,600)
    text(im,1520,604,["000000","低 6 位","6 个方向","true","001000","001000","8","0"][i],59,GREEN,2)
    return im

def rebuild(i,t):
    u=ease(t)
    z=ease(t) if i==1 else float(i==2)
    alt=.52+.88*z
    B=[rock3(j,bits=63,hi_bits=8 if j==13 else 0,hi_color=COBALT,
             offset=(-6*(1-z) if j%3==2 else 0,0,0)) for j in range(27) if j!=16]
    im,m=render(B,.24*(1-z),alt,7.4,(0,1.8+.42*z,0),center=655)
    text(im,1460,304,"13 号格",58)
    text(im,1460,450,f"{after[13]:06b}   =   {after[13]}",55,blue,2)
    text(im,1460,576,"第 3 位    +y",44,GREEN)
    if i==2:
        p=project(m,(0,2.22,0))
        ring(im,p,45,white,4)
        line(im,(p[0]+45,p[1]),(1140,575),blue,4)
    return im

def law(i,t):
    im=canvas()
    if i<=4:
        text(im,960,100,"表面数量的变化",54)
        for a,(k,j,title) in enumerate([("n3_top",16,"顶面中央"),("n2_corner",7,"顶角"),("n3_cavity",13,"内部")]):
            v=TRACE[k]
            x=400+a*560
            mask=v["before"][j]
            cube=box(0,0,0,1,1,1,"#bacacf",63,mask,AMBER)
            img,_=render([cube],.64,.52,5.75,(0,0,0))
            im.paste(img.crop((730,265,1190,647)),(x-230,164))
            text(im,x,576,title+("     k = "+str(mask.bit_count()) if i>=1 else ""),39)
            text(im,x,661,f"{sum(m.bit_count() for m in v['before'])}  →  {sum(m.bit_count() for m in v['after'])}",50,blue)
        if i>=2:text(im,960,807,["减少 k 面","增加 6 − k 面","(6 − k) − k = 6 − 2k"][i-2],59,GREEN)
    elif i<=6:
        v=TRACE["edge"]
        msk=v["before" if i==5 else "after"]
        B=[rock3(j,bits=m,hi_bits=m if i==5 and j==17 else m&~v["before"][j],hi_color=AMBER if i==5 else TEAL) for j,m in enumerate(msk) if m]
        im,_=render(B,.48-.32*ease((i-5+t)/2),.64,7.2,(0,1.8,0),center=605)
        text(im,1430,255,"棱的中点    k = 2",49)
        text(im,1430,450,"54 − 2 + 4 = 56" if i==6 else "54 → ?",65,GREEN)
    else:
        text(im,960,125,"单格移除实验",56)
        for a,(n,count) in enumerate(TRACE["exhaust_per_n"].items()):
            x=320+320*a
            text(im,x,295,"边长 "+n,42)
            text(im,x,430,str(count),86,blue,2)
            if i>=8:text(im,x,555,"全量 = 局部",36,GREEN)
        if i==9:text(im,960,736,f"{TRACE['exhaust_checked']} 次逐格一致      面数变化 = 6 − 2k",53,GREEN)
    return im

def dependency(i,t):
    im=canvas()
    rev=i>=3
    text(im,960,115,"哪些格子会影响 13 号的表面？" if not rev else "16 号格改变后，哪些记录需要更新？",52)
    ids=snap["valid_indices"] if rev else [13]+TRACE["neighbors_center_13"]["face"]
    x=405 if rev else 1505
    y=485
    d=ImageDraw.Draw(im)
    color=RUST if rev else blue
    text(im,x,y-96,"输入   16 号" if rev else "输出   13 号",47)
    text(im,x,y+24,"1 → 0" if rev else "001000",72,color,2)
    for a,j in enumerate(ids):
        yy=233+a*86
        progress=min(1,max(0,(t*len(ids)-a))) if i in (2,5) else float(i>5 or i==1)
        xx=1450 if rev else 475
        text(im,xx,yy,(f"记录  {j:2d}     {snap['before'][j]:2d} → {after[j]:2d}" if rev and progress else f"{'记录' if rev else '占用'}  {j:2d}"),38,GREEN if progress else grey,2)
        if progress:
            p,q=((620,y),(1180,yy)) if rev else ((655,yy),(1260,y))
            arrow(d,*p,p[0]+(q[0]-p[0])*progress,p[1]+(q[1]-p[1])*progress,color,4)
    if i>=6:text(im,960,825,"27 − 6 = 21    格沿用原记录",46,GREEN)
    return im
