#!/usr/bin/env python3
"""Generates original SVG cover art (own work, CC0). Run once; output in assets/covers/."""
import math, random
W, H = 800, 420
def wrap(body, c1, c2, extra=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>{extra}</defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>{body}</svg>'''
def save(n, s): open(f"assets/covers/{n}.svg", "w").write(s)

# space engineering: orbits
random.seed(3)
b = "".join(f'<circle cx="{random.randint(0,W)}" cy="{random.randint(0,H)}" r="{random.choice([.8,1.2,1.8])}" fill="#fff" opacity="{random.uniform(.3,.9):.2f}"/>' for _ in range(90))
b += '<g transform="translate(560 230)" fill="none" stroke="#9fb8ff" stroke-width="1.6">'
for rx, ry, rot, op in [(250,110,-20,.9),(190,80,-20,.6),(330,170,-20,.35),(140,140,0,.35)]:
    b += f'<ellipse rx="{rx}" ry="{ry}" transform="rotate({rot})" opacity="{op}" stroke-dasharray="{"6 7" if op<.5 else "0"}"/>'
b += '</g><circle cx="560" cy="230" r="54" fill="#3b82f6"/><circle cx="545" cy="215" r="54" fill="#60a5fa" opacity=".55"/><circle cx="560" cy="230" r="70" fill="none" stroke="#bfdbfe" opacity=".25" stroke-width="8"/>'
ang = math.radians(-20); x = 560 + 250*math.cos(math.radians(40))*math.cos(ang) - 110*math.sin(math.radians(40))*math.sin(ang); y = 230 + 250*math.cos(math.radians(40))*math.sin(ang) + 110*math.sin(math.radians(40))*math.cos(ang)
b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#fde68a"/><circle cx="{x:.0f}" cy="{y:.0f}" r="18" fill="#fde68a" opacity=".25"/>'
save("space", wrap(b, "#0b1030", "#1e2a78"))

# viscous flow: parabolic profile between plates + streamlines
b = '<rect x="0" y="70" width="800" height="14" fill="#042f2e" opacity=".55"/><rect x="0" y="336" width="800" height="14" fill="#042f2e" opacity=".55"/>'
for i in range(9):
    y = 105 + i*28
    t = (y-210)/126
    amp = 1 - t*t
    path = f'M0 {y} ' + " ".join(f'Q{100+k*200} {y+(-1)**k*14*amp} {200+k*200} {y}' for k in range(4))
    b += f'<path d="{path}" fill="none" stroke="#ccfbf1" stroke-width="2.4" opacity="{.25+.6*amp:.2f}" stroke-linecap="round"/>'
pts = " ".join(f'{130+ (1-((y-210)/126)**2)*330:.0f},{y}' for y in range(84, 337, 6))
b += f'<polyline points="130,84 {pts} 130,336" fill="#5eead4" fill-opacity=".18" stroke="#99f6e4" stroke-width="3" stroke-dasharray="1 0"/>'
for y in range(112, 337, 42):
    t = (y-210)/126; l = (1-t*t)*330
    b += f'<line x1="130" y1="{y}" x2="{130+l:.0f}" y2="{y}" stroke="#f0fdfa" stroke-width="2.4"/><path d="M{130+l:.0f} {y} l-9 -5 v10z" fill="#f0fdfa"/>'
save("viscous", wrap(b, "#064e4b", "#0e7490"))

# control: step response + grid
b = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#fff" opacity=".07"/>' for y in range(40, H, 40))
b += "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#fff" opacity=".07"/>' for x in range(40, W, 40))
pts = []
for i in range(0, 700, 4):
    t = i/60
    v = 1 - math.exp(-0.5*t)*(math.cos(1.6*t) + .31*math.sin(1.6*t)) if t > 0 else 0
    pts.append(f"{60+i},{350-v*210:.1f}")
b += '<line x1="60" y1="140" x2="760" y2="140" stroke="#fde68a" stroke-dasharray="7 7" stroke-width="2" opacity=".8"/>'
b += f'<polyline points="{" ".join(pts)}" fill="none" stroke="#a7f3d0" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
b += '<g fill="none" stroke="#fff" stroke-width="2.4" opacity=".75"><rect x="60" y="40" width="70" height="44" rx="8"/><rect x="190" y="40" width="70" height="44" rx="8"/><circle cx="160" cy="62" r="0"/><path d="M20 62h40M130 62h60M260 62h60M300 62v70" stroke-linecap="round"/></g>'
save("control", wrap(b, "#1e1b4b", "#065f46"))

# compressible flow: wedge with shocks and mach diamonds
b = ""
for i in range(7):
    y = 60 + i*45
    b += f'<line x1="0" y1="{y}" x2="260" y2="{y}" stroke="#fed7aa" stroke-width="2.4" opacity=".6" stroke-dasharray="14 10"/>'
b += '<polygon points="260,210 560,210 260,300" fill="#7c2d12"/><polygon points="260,210 560,210 260,300" fill="none" stroke="#fed7aa" stroke-width="3"/>'
b += '<path d="M260 210 L520 20" stroke="#fff" stroke-width="4" opacity=".95"/><path d="M260 210 L540 70" stroke="#fdba74" stroke-width="2.4" opacity=".6"/>'
b += '<path d="M260 210 L560 135 L760 190" fill="none" stroke="#fed7aa" stroke-width="2.4" opacity=".55"/>'
for k, cx in enumerate([620, 690, 750]):
    b += f'<path d="M{cx-28} 250 L{cx} 230 L{cx+28} 250 L{cx} 270z" fill="#fb923c" opacity="{.8-k*.2:.2f}"/>'
save("compressible", wrap(b, "#7c2d12", "#be123c"))

# quantum: wave packet + orbitals
b = ""
for i, (a, c) in enumerate([(0,"#c4b5fd"),(1,"#e9d5ff")]):
    pts = " ".join(f"{x},{215 - (math.exp(-((x-400)/170)**2))*(95-a*35)*math.cos((x-400)*(.055+a*.02)):.1f}" for x in range(20, 781, 4))
    b += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{4-a}" opacity="{.95-a*.4}" stroke-linejoin="round"/>'
env = " ".join(f"{x},{215 - math.exp(-((x-400)/170)**2)*95:.1f}" for x in range(20, 781, 6)) + " " + " ".join(f"{x},{215 + math.exp(-((x-400)/170)**2)*95:.1f}" for x in range(780, 19, -6))
b += f'<polygon points="{env}" fill="#ddd6fe" opacity=".14"/><line x1="20" y1="215" x2="780" y2="215" stroke="#fff" opacity=".25"/>'
random.seed(7)
b += "".join(f'<circle cx="{(x:=random.gauss(400,85)):.0f}" cy="{random.gauss(215,60):.0f}" r="1.7" fill="#fff" opacity=".45"/>' for _ in range(160))
b += '<text x="40" y="80" font-family="Georgia,serif" font-size="46" fill="#fff" opacity=".7" font-style="italic">iħ ∂ψ/∂t = Ĥψ</text>'
save("quantum", wrap(b, "#2e1065", "#6d28d9"))

# generic
b = "".join(f'<circle cx="{random.randint(0,W)}" cy="{random.randint(0,H)}" r="{random.randint(30,120)}" fill="#fff" opacity=".05"/>' for _ in range(9))
save("generic", wrap(b, "#1f2937", "#374151"))
