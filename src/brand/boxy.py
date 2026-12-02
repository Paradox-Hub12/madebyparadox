from shapely.geometry import Polygon, box
from shapely.affinity import translate
from shapely.ops import unary_union
H,S,W,C=88,20,68,16
def tri(*p): return Polygon(p)
def P_(w=W):
    g=unary_union([box(0,0,S,H),box(0,0,w,56)]).difference(box(S,S,w-S,56-S))
    return g.difference(tri((w-C,0),(w,0),(w,C)))
def R_():
    g=P_()
    leg=Polygon([(26.2,50),(50.2,50),(72,88),(48,88)])
    return unary_union([g,leg]),72
def A_():
    g=box(0,0,W,H).difference(box(S,S,W-S,44)).difference(box(S,62,W-S,H))
    return g.difference(tri((0,0),(C,0),(0,C))).difference(tri((W-C,0),(W,0),(W,C)))
def D_():
    c=22
    g=box(0,0,W,H).difference(box(S,S,W-S,H-S))
    return g.difference(tri((W-c,0),(W,0),(W,c))).difference(tri((W,H-c),(W,H),(W-c,H)))
def O_():
    g=box(0,0,W,H).difference(box(S,S,W-S,H-S))
    return g.difference(tri((0,0),(C,0),(0,C))).difference(tri((W,H-C),(W,H),(W-C,H)))
def word(gap=10):
    parts=[(P_(),W),R_ and None]
    seq=[(P_(),W),(A_(),W),R_(),(A_(),W),(D_(),W),(O_(),W)]
    # order: P A R A D O
    out=[];x=0
    for g,w in seq:
        out.append(translate(g,x,0)); x+=w+gap
    return unary_union(out), x

_XA=[(8,6),(32,6),(92,94),(68,94)]; _XB=[(68,6),(92,6),(32,94),(8,94)]
def F_():
    g=unary_union([box(0,0,S,H),box(0,0,W,S),box(0,34,W-12,34+S)])
    return g.difference(tri((W-C,0),(W,0),(W,C))),W
def E_():
    g=unary_union([box(0,0,S,H),box(0,0,W,S),box(0,34,W-12,34+S),box(0,H-S,W,H)])
    return g.difference(tri((W-C,0),(W,0),(W,C))).difference(tri((W,H-C),(W,H),(W-C,H))),W
def L_():
    g=unary_union([box(0,0,S,H),box(0,H-S,W-8,H)])
    return g.difference(tri((W-8,H-C),(W-8,H),(W-8-C,H))),W-8
def I_(): return box(0,0,S,H),S
def G_():
    g=box(0,0,W,H).difference(box(S,S,W-S,H-S))
    g=g.difference(box(W-S,S,W,40))
    g=unary_union([g,box(36,44,W,44+S)])
    return g.difference(tri((0,0),(C,0),(0,C))).difference(tri((W,H-C),(W,H),(W-C,H))),W
def X_():
    from shapely.geometry import Polygon
    g=unary_union([Polygon(_XA),Polygon(_XB)])
    return translate(g,-8,-6),84
LET={'P':lambda:(P_(),W),'A':lambda:(A_(),W),'R':R_,'D':lambda:(D_(),W),'O':lambda:(O_(),W),
     'F':F_,'E':E_,'L':L_,'I':I_,'G':G_,'X':X_}
def boxword(text,gap=10):
    out=[];x=0
    for ch in text:
        g,w=LET[ch](); out.append(translate(g,x,0)); x+=w+gap
    return unary_union(out), x-gap

def B_():
    g=box(0,0,W,H).difference(box(S,S,W-S,34)).difference(box(S,54,W-S,H-S))
    return g.difference(tri((W-C,0),(W,0),(W,C))).difference(tri((W,H-C),(W,H),(W-C,H))),W
def C_():
    g=box(0,0,W,H).difference(box(S,S,W,H-S))
    return g.difference(tri((0,0),(C,0),(0,C))).difference(tri((W,H-C),(W,H),(W-C,H))),W
def H_():
    return unary_union([box(0,0,S,H),box(W-S,0,W,H),box(0,34,W,54)]),W
def J_():
    g=unary_union([box(W-S,0,W,H),box(0,H-S,W,H),box(0,52,S,H)])
    return g.difference(tri((W,H-C),(W,H),(W-C,H))),W
def K_():
    up=Polygon([(S,54),(S,30),(S+20.4+0,0),(S+44.4,0)])
    lo=Polygon([(S,34),(S,58),(S+20.4,88),(S+44.4,88)])
    up=Polygon([(S,58),(S,34),(S+23.1,0),(S+47.1,0)])
    lo=Polygon([(S,30),(S,54),(S+23.1,88),(S+47.1,88)])
    return unary_union([box(0,0,S,H),up,lo]),S+47
def M_():
    w=84
    g=unary_union([box(0,0,w,S),box(0,0,S,H),box(32,0,52,H),box(w-S,0,w,H)])
    return g.difference(tri((w-C,0),(w,0),(w,C))),w
def N_():
    return unary_union([box(0,0,S,H),box(W-S,0,W,H),Polygon([(0,0),(24,0),(W,H),(W-24,H)])]),W
def S_():
    g=unary_union([box(0,0,W,S),box(0,0,S,54),box(0,34,W,54),box(W-S,34,W,H),box(0,H-S,W,H)])
    return g.difference(tri((0,0),(C,0),(0,C))).difference(tri((W,H-C),(W,H),(W-C,H))),W
def T_():
    return unary_union([box(0,0,W,S),box(W/2-10,0,W/2+10,H)]),W
def U_():
    g=box(0,0,W,H).difference(box(S,0,W-S,H-S))
    return g.difference(tri((W,H-C),(W,H),(W-C,H))).difference(tri((0,H-C),(C,H),(0,H))),W
def V_():
    return unary_union([Polygon([(0,0),(22,0),(44,H),(24,H)]),Polygon([(W,0),(W-22,0),(W-44,H),(W-24,H)])]),W
def W_():
    w=84
    g=unary_union([box(0,H-S,w,H),box(0,0,S,H),box(32,0,52,H),box(w-S,0,w,H)])
    return g.difference(tri((w,H-C),(w,H),(w-C,H))),w
def Y_():
    g=unary_union([Polygon([(0,0),(22,0),(44,50),(24,50)]),Polygon([(W,0),(W-22,0),(W-44,50),(W-24,50)]),box(24,46,44,H)])
    return g,W
def Z_():
    g=unary_union([box(0,0,W,S),box(0,H-S,W,H),Polygon([(W-24,S),(W,S),(24,H-S),(0,H-S)])])
    return g,W
LET.update({'B':B_,'C':C_,'H':H_,'J':J_,'K':K_,'M':M_,'N':N_,'S':S_,'T':T_,'U':U_,'V':V_,'W':W_,'Y':Y_,'Z':Z_})
