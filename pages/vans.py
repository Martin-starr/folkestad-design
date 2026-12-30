"""Six vehicles in line, side view, to one scale (centimetres). Drawn from their usual outside measures, simplified."""
def wheel(x,r=33): return f'<circle cx="{x}" cy="{-r}" r="{r}"/><circle cx="{x}" cy="{-r}" r="{round(r*.42)}"/>'
def under(L,xr,xf,y=-38,a=43): return f'L{xf+a} {y}A{a} {a} 0 0 0 {xf-a} {y}L{xr+a} {y}A{a} {a} 0 0 0 {xr-a} {y}'
def panel(L,H,xr,xf,wx,wy,ny,rx,rd,door=None,r=33):
    # wx,wy foot of the windscreen, ny height of the nose, rx where the roof ends, rd how much it has dropped by the top of the glass
    tx=L-rx+rd*.75; ty=-(H-rd)
    p=f'M4 -38V{-(H-14)}Q4 {-H} 20 {-H}H{L-rx-20}Q{L-rx+8} {-H} {tx:.0f} {ty:.0f}L{L-wx} {-wy}Q{L-wx+16} {-wy+6} {L-wx+34} {-wy+11}L{L-30} {-(ny+12)}Q{L-8} {-ny} {L-6} {-(ny-24)}L{L-2} -52Q{L} -38 {L-12} -38{under(L,xr,xf)}Z'
    gx=tx-10; w=f'<path d="M{gx:.0f} {ty+12:.0f}L{L-wx-14} {-wy-1}H{gx-58:.0f}V{ty+12:.0f}Z"/>'
    d=f'<path d="M{gx-67:.0f} {ty+4:.0f}V-46M{L-wx-8} {-wy+2}L{L-wx-10} -72"/>'
    if door: d+=f'<path d="M{door[0]} {-H+22}V-46M{door[1]} {-H+22}V-46M{door[0]} {-(wy-14)}H{door[1]}"/>'
    return f'<path class="b" d="{p}"/>{w}{d}{wheel(xr,r)}{wheel(xf,r)}'
def curtain(L=860,H=350):
    c=''.join(f'M{x} -118V{-H+16}' for x in range(46,L-215,43)); return f'<path class="b" d="M4 -104V{-H}H{L-196}V-104Z"/><path d="M4 {-H+16}H{L-196}M4 -118H{L-196}{c}"/><path class="b" d="M{L-184} -50V-268Q{L-184} -280 {L-170} -280H{L-82}Q{L-68} -280 {L-60} -266L{L-14} -168Q{L-8} -156 {L-8} -140V-60Q{L-8} -50 {L-18} -50L{L-62} -50A48 48 0 0 0 {L-158} -50Z"/><path d="M{L-164} -258H{L-84}L{L-42} -166H{L-164}ZM{L-164} -150V-104"/><path class="b" d="M60 -104H{L-196}V-84H60Z"/>{wheel(170,42)}{wheel(L-110,42)}'
def luton(L=700,H=322):
    return f'<path class="b" d="M{L-214} -38V-214H{L-160}Q{L-150} -214 {L-142} -204L{L-98} -146L{L-30} -122Q{L-8} -112 {L-6} -88L{L-2} -52Q{L} -38 {L-12} -38L{L-49} -38A43 43 0 0 0 {L-135} -38Z"/><path d="M{L-196} -200H{L-162}L{L-114} -146H{L-196}ZM{L-200} -132V-46"/><path class="b" d="M4 -76V{-H}H{L-96}V-218H{L-222}V-76Z"/><path d="M4 {-H+12}H{L-96}M60 -76V-58H{L-222}"/>{wheel(150)}{wheel(L-92)}'
V=[('7½ t curtain-sider',860,350,curtain()),('Mercedes Sprinter, long and high',697,282,panel(697,282,175,592,112,150,104,236,52,(304,414))),('Iveco Daily Luton',700,322,luton()),('LDV Maxus',570,254,panel(570,254,150,472,108,146,100,212,44,(206,304))),('Citroën Berlingo',438,184,panel(438,184,92,352,104,118,84,190,28,None,31)),('Peugeot Partner',438,184,panel(438,184,92,352,104,118,84,190,28,(141,185),31))]
def fleet(): return ''.join(f'<li style="--l:{L/100}"><svg viewBox="-3 {-H-6} {L+6} {H+8}" aria-hidden="true">{g}</svg><span>{n}</span></li>' for n,L,H,g in V)
if __name__=='__main__':
    open('/tmp/v.html','w').write('<style>body{margin:30px;background:#fff}ul{display:flex;align-items:flex-end;gap:26px;list-style:none;padding:0}li{width:calc(var(--l)*36px)}svg{width:100%;fill:none;stroke:#10303c;stroke-width:1.6;overflow:visible}svg *{vector-effect:non-scaling-stroke}.b{fill:#fff}</style><ul>'+fleet()+'</ul><title>ok</title>')
