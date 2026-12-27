"""32px parts drawn at final resolution. Each row is an assembly in catalogue order.
H/V shaft, B casting, D brace, E elbow, R race, G gear, F impeller, A instrument,
S screw, W winding, T tank, M mesh, P pan, N nozzle, X prism, C circuit, U saddle.
"""
import math
from PIL import Image,ImageDraw,ImageFilter
def draw(p):
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    palette=dict(zip('sidcbyrgaewkpt','aebbc6 727e8b 424956 c67339 d9a744 f3bd30 c84332 54a053 38bac2 427dc2 d6e2e3 292533 9866bd 729091'.split()))
    palette['t']=['878689','599dbb','b5b2c9','d59be0'][p['tier']-1]
    dark=(31,29,38)
    def color(c,n=0):return tuple(max(0,min(255,v+n)) for v in bytes.fromhex(palette[c]))
    def rect(x,y,u,v,c):d.rectangle((x,y,u,v),c)
    def ln(c,*xy):d.line(xy,c)
    def disk(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
    def box(x,y,w,h,c):
        rect(x,y,x+w-1,y+h-1,color(c))
        ln(color(c,49),x,y+h-1,x,y,x+w-1,y)
        ln(color(c,-51),x,y+h-1,x+w-1,y+h-1,x+w-1,y)
        if w>6 and h>5:ln(color(c,18),x+1,y+h-3,x+1,y+1,x+w-3,y+1)
    def shaft(x,y,w,h,c,vertical=False):
        n=w if vertical else h
        for j in range(n):
            a=(0,38,65,22,3,-13,-38,-72)[round(j*7/(n-1))]
            if vertical:ln(color(c,a),x+j,y,x+j,y+h-1)
            else:ln(color(c,a),x,y+j,x+w-1,y+j)
    def rim(x,y,r,c,hole=0):
        disk(x,y,r,color(c,-58))
        d.pieslice((x-r,y-r,x+r,y+r),135,315,color(c,48))
        disk(x,y,r-1,color(c))
        if hole:
            disk(x,y,hole+1,color(c,31))
            d.pieslice((x-hole-1,y-hole-1,x+hole+1,y+hole+1),135,315,color(c,-67))
            disk(x,y,hole,dark)
    def pin(x,y):
        disk(x,y,1,dark);d.point((x,y-1),color('w'))
    def slant(x,y,u,v,c,width=5):
        for j in range(width):
            d.line((x,y+j,u,v+j),color(c,[51,19,0,-24,-60][j]))
    def piece(token):
        op,c=token[:2];x,y,w,h=map(int,token[2:].split(','))
        if op=='H':shaft(x,y,w,h,c)
        if op=='V':shaft(x,y,w,h,c,True)
        if op=='B':box(x,y,w,h,c)
        if op=='D':slant(x,y,w,h,c)
        if op=='E':
            shaft(x,y,5,h,c,True);shaft(x,y,w,5,c)
            box(x-1,y-1,7,7,c);pin(x+2,y+2)
        if op=='U':
            box(x,y,5,h,c);box(x+w-5,y,5,h,c);box(x,y+h-5,w,5,c)
            for a in [x+2,x+w-3]:pin(a,y+2);pin(a,y+h-3)
        if op=='R':rim(x,y,w,c,h)
        if op in 'GFA':
            def pt(rad,theta):return round(x+rad*math.cos(theta)),round(y+rad*math.sin(theta))
            if op=='G':
                for k in range(h):
                    a=k*math.tau/h
                    u,v=pt(w,a);box(u-1,v-1,4,4,c)
                rim(x,y,w,c,w//2)
                for j in range(3):
                    d.line([(x,y),pt(w-2,math.tau*j/3)],color(c),2)
                rim(x,y,max(2,w//3),c,1)
            elif op=='F':
                rim(x,y,w,'i',w-2)
                for k in range(h):
                    a=k*math.tau/h
                    poly=[pt(2,a),pt(w-2,a),pt(w-2,a+2.9/h),pt(3,a+4/h)]
                    d.polygon(poly,color(c));d.line(poly[:2],color(c,58))
                rim(x,y,2,'s')
            else:
                rim(x,y,w,'i');disk(x,y,w-2,color('w'))
                for j in range(7):d.point(pt(w-3,math.pi+j*math.pi/6),dark)
                d.line([(x,y),pt(w-3,h*.1)],color('r'),2);pin(x,y)
        if op=='S':
            shaft(x+2,y,w-4,h,'i',True)
            for j in range(y,y+h-3,4):
                ln(color(c,-45),x,j+3,x+w-1,j+1)
                ln(color(c,39),x,j+2,x+w-1,j)
        if op=='W':
            shaft(x,y,w,h,'d')
            for a in range(x+2,x+w-2,3):
                shaft(a,y,2,h,c,True);rect(a,y+2,a+1,y+3,color(c,61))
            for a in (x-1,x+w-2):shaft(a,y-1,3,h+2,'i',True)
        if op=='T':
            d.rounded_rectangle((x,y,x+w-1,y+h-1),w//2,color(c,-48))
            shaft(x,y+3,w,h-6,c,True)
            shaft(x+2,y,w-4,3,'s',True)
            for j in (y+3,y+h-6):box(x-1,j,w+2,3,'i')
        if op=='M':
            box(x,y,w,h,'i');rect(x+1,y+1,x+w-2,y+h-2,dark)
            for j in range(y+2,y+h-1,3):ln(color(c),x+1,j,x+w-2,j)
            for j in range(x+2,x+w-1,4):ln(color(c,34),j,y+1,j,y+h-2)
        if op=='P':
            for j in range(h):
                a=round(j*w*.27/h);shaft(x+a,y+j,w-2*a,1,c,True)
            box(x-1,y,w+2,3,c);rect(x+2,y+1,x+w-3,y+1,dark)
        if op=='N':
            for j in range(w):
                a=round(j*h*.34/w);shaft(x+j,y+a,1,max(2,h-2*a),c)
            box(x,y-1,3,h+2,'i')
        if op=='X':
            d.polygon([(x,y+h//2),(x+w//2,y),(x+w,y+h//2),(x+w//2,y+h)],color(c,-48))
            d.polygon([(x,y+h//2),(x+w//2,y),(x+w//2,y+h)],color(c,30))
            ln(color('w'),x+1,y+h//2,x+w//2,y+1)
        if op=='C':
            box(x,y,w,h,c)
            for a in range(x+2,x+w-1,3):
                rect(a,y+h-3,a+1,y+h,color('b'));ln(color(c,63),a,y+1,a,y+h-5)
            box(x+3,y+3,w-6,h-7,'d');rect(x+4,y+4,x+5,y+5,color('w'))
    family,n=p['key'].split('_')
    row=(MOUNTS if family=='mount' else DRIVES)[int(n)-(family=='drive')]
    for token in row.split():piece(token)
    alpha=im.getchannel('A')
    assert alpha.getbbox() and all(0<q<32 for q in alpha.getbbox()),p['key']
    result=Image.new('RGBA',im.size,dark);result.putalpha(alpha.filter(ImageFilter.MaxFilter(3)))
    result.alpha_composite(im)
    return result

MOUNTS="""Ut4,5,24,21 Ds6,18,14,23 Ds17,23,25,18
Hi2,12,28,8 Vi2,10,4,12 Vi26,10,4,12 Rs16,16,12,7 Rb16,16,6,4
Vs13,5,6,22 Ps5,5,22,13 Mi10,18,12,6
Hc2,11,28,10 Vi5,7,5,18 Vt22,7,5,18 Hs11,10,10,12
Gi9,23,5,6 Gi22,23,5,6 Bt3,13,26,7 Uc6,5,20,12
Si10,3,12,25 Ht6,7,20,6 Hs8,19,16,4
Ht11,6,17,4 Di3,20,13,5 Di18,21,28,6 Hs3,22,18,4 Ht12,5,17,4 Ds8,20,18,6 Ds13,20,23,6
Ut3,9,26,18 Me8,10,16,12 Hs6,6,20,4
Ms4,4,16,23 Vt20,7,6,18 Hc3,13,24,4
Bt3,22,26,5 Ds6,21,13,7 Ds18,7,25,21 Ri16,12,8,4
Hc2,9,28,5 Pi6,10,20,17 Hc11,24,10,4
Eb4,6,23,18 Vs22,8,5,17 Ha2,20,9,5 Ha20,20,9,5
Ht11,8,16,4 Dt3,21,13,8 Dt16,21,26,8 Hs6,16,18,4 Hc2,22,18,4
Pt6,4,20,19 Vi13,21,6,7 Hs10,22,12,4
Vs11,3,10,17 Pc7,16,18,11 Ht8,4,16,5
Ms8,5,16,17 Ut3,12,26,13 Hb7,6,18,3
Ht3,12,26,11 Vs6,6,6,10 Vs19,6,6,10 Vd13,20,6,8
Py5,11,22,16 Mi8,13,16,9 Ut8,4,16,10
Tg6,4,10,24 Ts17,4,9,24 Ht5,14,22,4
Bt3,7,26,18 Md6,10,20,12 Vb13,5,6,22
Bi3,3,6,6 Bi23,3,6,6 Bi3,23,6,6 Bi23,23,6,6 Rs16,16,13,7 Rb16,16,6,3 Ri16,6,2,1 Ri6,16,2,1 Ri26,16,2,1 Ri16,26,2,1
Ut3,7,26,21 Ps8,11,16,12 Rb6,10,4,2 Rb25,10,4,2
Vi6,4,5,24 Vi21,4,5,24 Hs3,6,26,8 Hs3,17,26,8 Rb7,10,3,1 Rb7,21,3,1
Dt4,22,17,4 Ds13,24,26,6 Di8,23,21,5 Hb3,22,14,4
Ut4,4,24,24 Hs5,4,22,4 Dt6,22,25,5
Vi12,2,8,28 Ht6,7,20,4 Hs6,20,20,5 Hc10,14,12,3
Bt3,15,26,9 Vs6,9,4,8 Vs14,5,4,12 Vs22,9,4,8 Ha5,20,22,3
Di2,22,22,2 Ri16,16,11,9 Mc8,8,16,16
Et6,4,19,20 Vt20,6,5,18 Tp10,9,10,19
Pt4,5,24,20 Md9,9,14,10 Hb8,22,16,4
Es5,4,20,21 Vs20,4,5,23 Wc8,9,14,14
Va11,3,10,26 Hs8,4,16,4 Hs8,24,16,4 Mi10,10,12,12
Vt4,7,6,18 Vt22,7,6,18 Mg10,5,12,22
Ns4,7,24,18 Vi3,6,6,20 Ha23,13,7,6
Ut3,6,26,20 Ha7,13,18,7 Vs12,6,8,16
Dt3,17,10,8 Ht4,18,20,6 Ds22,18,28,9 Hc9,9,20,4
Vs13,4,6,23 Ht5,6,22,6 Hi5,22,22,5 Vb4,12,5,6
Ut4,4,24,22 Cg9,7,14,15
Ds4,23,16,4 Ds16,4,27,23 Ht2,24,28,4 Ht8,14,16,4
Dc5,5,16,15 Dc16,15,27,5 Vs13,16,7,13
Wc5,7,22,18 Ht3,13,26,5
Pw5,5,22,19 Ht8,21,16,5 Ri15,12,4,2
Rt16,16,12,9 Ri16,16,8,6 Hb14,2,4,7 Hb14,24,4,6
Vb4,4,5,24 Vb23,4,5,24 Da8,5,23,19 Da8,19,23,5
Mt4,5,15,22 Ms14,9,14,18
Pi4,9,24,16 Hw6,7,20,4 Ht11,24,10,4
St12,14,8,15 Ut7,5,18,14 Xa12,3,8,12
Vs12,3,8,16 Ht6,15,20,6 Hb3,21,26,5
Vr5,5,6,22 Vc13,5,6,22 Vr21,5,6,22 Hi3,8,26,4 Hi3,21,26,4
Cg3,5,26,21 Vt7,8,4,13 Vt21,8,4,13""".splitlines()

DRIVES="""He2,14,28,9 Ve12,4,8,14 Ri16,17,9,5 Rb16,17,4,1
Vb13,13,6,15 Hi7,23,18,4 As16,12,10,39
Vs14,5,5,22 Fa15,11,9,5 Xe11,17,10,12
Et4,5,22,18 Te13,7,12,21 Ms6,11,8,13
Hc3,9,26,14 Vi6,6,4,20 Vi22,6,4,20 As16,14,7,51
Vc6,5,6,22 Vc20,5,6,22 Hs3,13,26,6 Gr16,16,7,6
Hc3,20,26,6 Wc6,9,20,11 Vs13,3,6,9
Vt13,3,6,22 Gs16,8,5,6 Dg5,16,26,22 Dg5,22,26,16
Bi4,9,20,17 Vc20,4,6,20 Hr6,21,16,4 Fi13,15,8,5
Hc3,18,26,6 Gs14,14,11,12 Rb14,14,4,1
Vt12,3,8,21 Si9,11,14,15 Hs6,5,20,5 Xi11,21,10,8
Gi10,12,7,7 Gs21,19,7,7
Mt3,10,26,14 Di4,21,25,5 Gb10,20,6,6
Hi2,14,28,6 Rb15,16,11,8 Ds7,21,22,7 Ri15,16,4,1
He3,11,26,10 Fa11,15,9,6 Vi23,7,4,18
Mi5,5,22,16 Hs4,21,24,5 Gc16,22,5,6
Vt13,3,6,23 Ha6,21,20,6 Fa16,10,7,4
Hs3,17,26,7 Vc6,7,4,13 Vc22,7,4,13 Wb10,9,12,10
Pi5,4,22,12 Sc11,11,10,18
Bi3,16,26,10 Hr6,19,20,4 Vc12,5,8,13 Gs16,9,6,6
Hr4,13,24,7 Vc7,7,5,18 Vc20,7,5,18 Xb11,3,10,16
Hg3,6,26,8 Hi3,16,26,8 Gs10,20,6,7
Hc5,6,22,5 Vs6,9,6,18 Vs20,9,6,18 Va14,11,4,12
Ds4,23,23,4 Gt23,8,5,6 Fa10,21,7,3
Dt3,21,19,6 Dt12,23,28,8 Gs8,22,5,6 Gs23,9,5,6
Dt6,23,15,7 Dt15,7,25,23 Hs3,6,26,5 Vc25,8,4,20 Rb15,10,5,2
Pt4,4,24,11 Hi6,16,20,8 Gc13,20,7,7
Hi2,11,28,10 Wc8,7,12,18 Vr21,6,5,20
Ht3,13,26,7 Tb5,5,9,22 Ti18,3,9,26
Et5,4,21,21 Ms8,12,15,12 Ra23,20,6,3
Vc13,3,6,26 Ht5,6,22,4 Ht5,14,22,4 Ht5,22,22,4
Ft11,11,9,4 Fs21,21,8,6
Es5,8,23,17 Tg8,5,11,22 As22,13,7,36
Vt5,9,6,16 Vt21,9,6,16 My10,6,12,20 Gs16,20,6,6
Va8,3,5,25 Va19,3,5,25 Wt6,9,20,12
Vg11,4,10,23 Hg3,12,26,8 Ri16,16,8,4
Tt5,7,12,21 Vc19,8,6,19 As18,10,8,53
Pg4,5,24,13 Gs16,21,7,8
Rt15,15,12,8 Wp8,9,16,13 Vb24,13,5,14
Vi4,6,4,21 Vi24,6,4,21 Bt5,3,22,6 Vs12,7,8,13 Hr6,17,20,5 Hi3,24,26,4
Hc2,13,27,6 Wt5,9,13,14 Ns18,10,12,12
Dc4,4,23,12 Pi9,9,18,13 Rb8,10,5,2 Vr15,20,5,8
Vt4,4,5,24 Vt23,4,5,24 Hs5,6,22,9 Hs5,17,22,9
Hc2,14,28,4 Rc11,15,9,4 Rc11,15,3,1 Vi22,8,5,16
Hs2,10,24,12 Vt4,7,5,18 Rs20,16,10,6
Ds5,18,22,4 Db10,22,27,8 Gi10,20,7,7
Hi4,21,24,5 Gt11,13,8,6 Gb23,19,5,6
Ur5,4,22,23 Bs5,4,5,7 Bs22,4,5,7 Gi16,21,6,6
Vt14,3,5,22 Pg5,10,22,15 Hs9,23,14,4
He2,13,28,7 Fa16,16,12,7
Vt10,3,12,18 Hi6,6,20,6 Sc8,14,16,15
Te9,4,14,24 Hi4,6,24,5 Re16,21,8,4
Et5,4,21,22 Vi20,6,6,19 As13,17,9,31
Wc4,9,24,15 Rs16,16,9,6 Xy11,9,10,14
Hs2,14,28,7 Wt7,10,18,14 As16,10,7,55
Tc4,5,11,22 Te17,5,11,22 Hi2,14,28,5
Ds5,24,24,5 Wp4,7,14,11 Rb22,21,6,3
Tb9,3,14,26 Gs15,18,7,6
Vc5,4,6,23 Vi21,4,6,23 Wr9,11,14,10
Ea4,5,22,21 Tp12,7,12,20
Vt14,2,4,20 Rg15,20,9,5 Xg11,13,8,12
Tg5,5,13,22 Ns16,11,13,10 Ht4,21,18,4
Ve5,4,5,22 Ve22,4,5,22 Ws8,8,16,15 Hb4,22,23,4
Gc16,16,11,9 Xr11,8,10,16
Hs2,12,28,8 Vt12,2,8,28 Ft16,16,11,8 Xa11,8,10,16
Va11,3,10,26 Ha4,9,24,4 Ha4,18,24,4 Rs15,15,6,2
Tt4,3,10,25 Tt18,3,10,25 As16,16,7,43
Vr5,5,5,22 Vr22,5,5,22 Wc9,10,14,12 Hs3,5,26,4
Et5,4,22,17 Ps7,13,18,12 As21,9,7,46
Hr3,12,26,8 Gs10,16,7,6 Gc23,16,5,5
Vt12,12,8,12 St11,3,10,16 Hi6,16,20,4 Pt5,21,22,7
Ht3,10,17,12 Ns17,8,13,16 Vb6,7,5,18
Cg4,8,17,17 Ds13,16,25,3 Ri25,7,4,1 Vb11,17,5,11
Cg4,4,24,23 Hs2,10,28,5 Vb13,12,5,11
Ms4,6,13,20 Es14,7,13,19 Fe20,19,8,4
Vt4,5,6,23 Tb11,3,10,25 Vt22,5,6,23 Hs3,16,26,4
Si11,3,10,26 Gt16,12,9,9 Hi8,22,16,5
Hi3,11,26,11 Rc14,16,10,7 Di8,9,21,19 Di8,19,21,9
Vi9,3,14,24 Hc5,9,22,5 Hc5,19,22,5 Xr12,9,8,12
Wt4,8,24,16 Fb12,16,9,6
Cp4,7,24,19 Ts10,3,12,23
Vg4,7,7,19 Vg21,7,7,19 Ha3,12,26,6 Rt16,15,8,5
Vt12,4,8,25 As16,11,9,49 Hc7,23,18,4
Hb3,12,26,8 Ra15,16,11,7 As15,16,6,56
Ma6,4,19,24 Ht3,10,26,4 Ht3,18,26,4
Vt12,2,8,28 Fs16,16,11,3
Pt5,6,22,18 Xg7,4,9,13 Xp15,7,10,14 Hs9,23,14,4
Ri16,16,10,7 Xw10,5,12,22 Hb4,14,24,4
Hs4,11,24,12 Gt15,16,10,8 Ra15,16,4,1
Si10,4,12,21 Ht4,10,24,6 Hi6,23,20,6
Et6,3,20,18 Xp9,8,14,21 Hi7,24,19,4
Vt13,2,6,12 Xa9,8,14,20 Ps6,19,20,9
Cp3,9,26,16 Vb9,5,4,15 Vb19,5,4,15 Hs5,4,22,4
Ds5,7,16,16 Dt16,16,26,4 Rb16,18,5,2 Vb4,10,4,15
Pw5,9,22,17 Vr12,3,8,12 Ri16,17,5,2
Ut4,4,24,23 Hp6,17,20,4 Hi6,22,20,4 Vs13,6,6,12
Wc3,9,16,14 Ft21,16,9,6
Tc5,3,11,25 Tr17,3,10,25 Hi3,10,26,4 Hi3,19,26,4
Va13,2,6,28 Ha2,13,28,6 Gt16,16,9,6
Gt11,11,8,7 Cp12,13,16,14
Ht3,23,23,5 Dt6,22,13,6 Ds13,6,26,11 Rb14,8,5,1 Vi24,13,4,9 Rg8,23,5,2
Tg5,5,10,22 Gs20,16,8,7
Fa15,12,10,4 Vt11,20,9,8
Fe16,16,13,5 Rs16,16,4,1
Te4,4,9,24 Te19,4,9,24 Fs16,16,7,4
Mi3,8,26,16 Fg16,16,9,6
Vp13,3,7,26 Xp6,6,20,20 Rs16,16,6,2
Ea4,5,23,19 Xe12,7,13,21
Vt13,13,7,12 Ft10,12,8,6 Fa22,12,7,5 Hi4,22,24,5""".splitlines()
assert len(MOUNTS)==50 and len(DRIVES)==109
