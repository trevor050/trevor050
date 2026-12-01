import random, math, sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'assets')
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif'

def caustic_defs(pid, w, h, freq, seed, tint_stops, surface_h, floor_y):
    # Two caustic webs: a bright "surface" band at the top and a dimmer floor below.
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in tint_stops)
    return f'''
    <linearGradient id="{pid}iri" x1="0" y1="0" x2="1" y2="0.35">{stops}</linearGradient>
    <radialGradient id="{pid}sun" cx="0.62" cy="-0.05" r="0.75">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.7"/>
      <stop offset="0.35" stop-color="#9fd8ff" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <filter id="{pid}web" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="{freq[0]} {freq[1]}" numOctaves="3" seed="{seed}" result="n">
        <animate attributeName="baseFrequency" dur="16s" values="{freq[0]} {freq[1]};{freq[0]*1.1:.4f} {freq[1]*0.92:.4f};{freq[0]} {freq[1]}" repeatCount="indefinite"/>
      </feTurbulence>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.33 0.33 0.33 0 0" result="g"/>
      <feComponentTransfer in="g" result="lines"><feFuncA type="table" tableValues="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0.3 0.12 0 0 0 0 0.55 0.22 0 0 0 0 0 0.85 0.34 0 0 0 0 1 0.4 0 0 1 0.4 0 0 0 0.95 0.38 0 0 0 0 0.75 0.3 0 0 0 0 0 0.5 0.2 0 0 0 0 0.3 0.12 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0"/></feComponentTransfer>
      <feGaussianBlur in="lines" stdDeviation="0.9" result="core"/>
      <feGaussianBlur in="lines" stdDeviation="5" result="bloom"/>
      <feComposite in="core" in2="bloom" operator="arithmetic" k1="0" k2="2.0" k3="0.45" k4="0" result="cb0"/>
      <feComponentTransfer in="cb0" result="hot"><feFuncA type="table" tableValues="0 0 0 0 0 0.25 1"/></feComponentTransfer>
      <feGaussianBlur in="hot" stdDeviation="11" result="hotglow"/>
      <feComposite in="cb0" in2="hotglow" operator="arithmetic" k1="0" k2="1" k3="0.8" k4="0" result="cb"/>
      <feComponentTransfer in="cb" result="lit"><feFuncA type="linear" slope="1"/></feComponentTransfer>
      <feColorMatrix in="lit" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r0"/>
      <feOffset in="r0" dx="-6" dy="-2" result="r"/>
      <feColorMatrix in="lit" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g0"/>
      <feOffset in="g0" dx="0.5" dy="2.5" result="gg"/>
      <feColorMatrix in="lit" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b0"/>
      <feOffset in="b0" dx="6" dy="1" result="b"/>
      <feBlend in="r" in2="gg" mode="screen" result="rg"/>
      <feBlend in="rg" in2="b" mode="screen" result="rgb"/>
      <feComponentTransfer in="rgb"><feFuncA type="gamma" amplitude="1.7" exponent="0.85" offset="0"/></feComponentTransfer>
    </filter>
    <filter id="{pid}grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{seed}" stitchTiles="stitch"/>
      <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.6 0.6 0.6 0 -0.75"/>
    </filter>
    <mask id="{pid}m"><rect width="{w}" height="{h}" fill="#fff" filter="url(#{pid}web)"/></mask>
    <linearGradient id="{pid}surf" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="1"/>
      <stop offset="{surface_h/h:.3f}" stop-color="#fff" stop-opacity="0.85"/>
      <stop offset="{min(0.99,(surface_h*2.4)/h):.3f}" stop-color="#fff" stop-opacity="0.1"/>
      <stop offset="{floor_y/h:.3f}" stop-color="#fff" stop-opacity="0.25"/>
      <stop offset="1" stop-color="#fff" stop-opacity="1"/>
    </linearGradient>
    <mask id="{pid}band"><rect width="{w}" height="{h}" fill="url(#{pid}surf)"/></mask>
    <filter id="{pid}blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{max(6,w/90):.1f}"/></filter>
    <filter id="{pid}spark" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.2"/></filter>
    '''

def rays(pid, w, h, cx, n, seed, spread):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = cx + (i - n/2) * spread + rnd.uniform(-spread*0.4, spread*0.4)
        top_w = rnd.uniform(6, 16) * w/1280
        bot_w = rnd.uniform(60, 150) * w/1280
        lean = rnd.uniform(-0.28, 0.28) * h
        op = rnd.uniform(0.07, 0.17)
        cls = "ra" if i % 2 else "rb"
        out.append(f'<polygon class="{cls}" points="{x-top_w:.1f},0 {x+top_w:.1f},0 {x+lean+bot_w:.1f},{h:.0f} {x+lean-bot_w:.1f},{h:.0f}" fill="#dff3ff" opacity="{op:.3f}"/>')
    return f'<g filter="url(#{pid}blur)">' + "".join(out) + "</g>"

def sparkles(w, h, n, seed, region):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    out = []
    cols = ["#ffffff", "#bff4ff", "#ffd8f6", "#fff1c4", "#d7d1ff"]
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.choice([0.7, 0.9, 1.1, 1.4, 1.9])
        c = rnd.choice(cols)
        d = rnd.uniform(2.4, 6.0); b = rnd.uniform(0, 5)
        star = ""
        if r >= 1.4:
            L = r * 5.5
            star = f'<path d="M{x-L:.1f} {y:.1f}H{x+L:.1f}M{x:.1f} {y-L:.1f}V{y+L:.1f}" stroke="{c}" stroke-width="0.6" stroke-opacity="0.75"/>'
        out.append(f'<g class="tw" style="animation-duration:{d:.1f}s;animation-delay:-{b:.1f}s"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.6:.1f}" fill="{c}" opacity="0.35" filter="url(#SPK)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}"/>{star}</g>')
    return "".join(out)


def bursts(pid, spots):
    out=[]
    for (x,y,r) in spots:
        out.append(f'''<g class="fl"><circle cx="{x}" cy="{y}" r="{r*3.2:.0f}" fill="url(#{pid}halo)" opacity="0.55"/>
      <circle cx="{x}" cy="{y}" r="{r*1.6:.0f}" fill="url(#{pid}ring)" opacity="0.9"/>
      <circle cx="{x}" cy="{y}" r="{r*0.55:.1f}" fill="#fff" filter="url(#{pid}spark)"/><circle cx="{x}" cy="{y}" r="{r*0.28:.1f}" fill="#fff"/>
      <path d="M{x-r*6:.0f} {y}H{x+r*6:.0f}M{x} {y-r*4:.0f}V{y+r*4:.0f}" stroke="#fff" stroke-width="{max(0.8,r*0.12):.1f}" stroke-opacity="0.8" filter="url(#{pid}spark)"/>
      <path d="M{x-r*2.6:.0f} {y-r*2.6:.0f}L{x+r*2.6:.0f} {y+r*2.6:.0f}M{x-r*2.6:.0f} {y+r*2.6:.0f}L{x+r*2.6:.0f} {y-r*2.6:.0f}" stroke="#fff" stroke-width="0.6" stroke-opacity="0.45"/></g>''')
    return "".join(out)

def burst_defs(pid):
    return f'''<radialGradient id="{pid}halo"><stop offset="0" stop-color="#fff" stop-opacity="0.9"/><stop offset="0.25" stop-color="#fff6d8" stop-opacity="0.45"/><stop offset="0.55" stop-color="#9fe8ff" stop-opacity="0.12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    <radialGradient id="{pid}ring"><stop offset="0.55" stop-color="#fff" stop-opacity="0"/><stop offset="0.66" stop-color="#ff7ad9" stop-opacity="0.35"/><stop offset="0.74" stop-color="#ffe27a" stop-opacity="0.35"/><stop offset="0.82" stop-color="#7affd4" stop-opacity="0.35"/><stop offset="0.9" stop-color="#7ab8ff" stop-opacity="0.3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'''

STYLE = '''<style>
  .ra { animation: sway 17s ease-in-out infinite alternate; }
  .rb { animation: sway 23s ease-in-out infinite alternate-reverse; }
  .tw { animation: tw 4s ease-in-out infinite; }
  .fl { animation: fl 6s ease-in-out infinite; }
  @keyframes fl { 0%,100% { opacity: 0.8; } 50% { opacity: 1; } }
  @keyframes sway { from { transform: translateX(-18px); } to { transform: translateX(18px); } }
  @keyframes tw { 0%,100% { opacity: 0.25; } 50% { opacity: 1; } }
  @media (prefers-reduced-motion: reduce) { .ra, .rb, .tw, .fl { animation: none; } }
  text { font-family: FONTX; }
</style>'''.replace('FONTX', FONT)

def scene(pid, w, h, rx, tint, seed, freq, surface_h, floor_y, ray_cx, nrays, spark_n, spark_region, text_fade, spots=()):
    d = caustic_defs(pid, w, h, freq, seed, tint, surface_h, floor_y).replace("SPK", pid+"spark")
    sp = sparkles(w, h, spark_n, seed+3, spark_region).replace("SPK", pid+"spark")
    fade = f'''<linearGradient id="{pid}fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#030408" stop-opacity="{text_fade[0]}"/>
      <stop offset="{text_fade[1]}" stop-color="#030408" stop-opacity="{text_fade[2]}"/>
      <stop offset="1" stop-color="#030408" stop-opacity="0"/></linearGradient>'''
    d = d + burst_defs(pid)
    return d + fade, f'''
    <rect width="{w}" height="{h}" fill="#030408"/>
    <rect width="{w}" height="{h}" fill="url(#{pid}sun)"/>
    {rays(pid, w, h, ray_cx, nrays, seed, w/22)}
    <g mask="url(#{pid}band)"><rect width="{w}" height="{h}" filter="url(#{pid}web)"/><rect width="{w}" height="{h}" fill="url(#{pid}iri)" mask="url(#{pid}m)" opacity="0.35" style="mix-blend-mode:screen"/></g>
    <rect width="{w}" height="{h}" filter="url(#{pid}grain)" opacity="0.22" mask="url(#{pid}band)" style="mix-blend-mode:screen"/>
    {sp}
    {bursts(pid, spots)}
    <rect width="{w}" height="{h}" fill="url(#{pid}fade)"/>'''

def svg(w, h, rx, title, desc, defs, body, texts, label=None):
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
    head += f'aria-labelledby="t d">\n  <title id="t">{title}</title>\n  <desc id="d">{desc}</desc>\n' if desc else f'aria-label="{label}">\n'
    return head + f'''  <defs>
    <clipPath id="clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>
    {defs}
    {STYLE}
  </defs>
  <g clip-path="url(#clip)">{body}
    {texts}
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{rx-0.5}" fill="none" stroke="#ffffff" stroke-opacity="0.10"/>
</svg>
'''

IRI = [(0, "#7fe7ff"), (0.28, "#ffffff"), (0.5, "#c8a8ff"), (0.72, "#fff0c9"), (1, "#8ff5e8")]
# Banner
d, b = scene("bn", 1280, 360, 22, IRI, 11, (0.0042, 0.019), 70, 300, 820, 9, 70, (560, 40, 1260, 345), (0.97, 0.4, 0.8), spots=((1185, 215, 20), (965, 30, 13), (1240, 60, 8), (880, 342, 8), (1010, 352, 6)))
texts = f'''<text x="76" y="94" font-size="13" font-weight="500" letter-spacing="4.4" fill="#9aa3b1">ULM</text>
    <text x="72" y="214" font-size="68" font-weight="200" letter-spacing="-1.2" fill="#f5f7fa">Trevor Rosato</text>
    <text x="76" y="262" font-size="21" font-weight="300" fill="#b3bac6">Software cost is collapsing. Distribution and people who care are the hard part.</text>
    <text x="1204" y="312" font-size="14" font-weight="400" text-anchor="end" letter-spacing="0.4" fill="#8b93a0">trevorrosato.com</text>'''
open(os.path.join(OUT, "banner.svg"), "w").write(svg(1280, 360, 22, "Trevor Rosato", "Software cost is collapsing. Distribution and people who care are the hard part.", d, b, texts))

cards = [
  ("card-honorly.svg", "ho", "HonorlyAI: Co-Founder and CTO. A K-12 AI agent platform", [(0, "#ff9ab8"), (0.4, "#ffffff"), (0.7, "#ffc2d6"), (1, "#d68cff")], 21, "CO-FOUNDER &amp; CTO", "HonorlyAI", 27, "A K-12 AI agent platform"),
  ("card-aeneas.svg", "ae", "Aeneas Technologies: AI Solutions Architect. K-12 cybersecurity", [(0, "#7fe7ff"), (0.45, "#ffffff"), (0.75, "#8ff5d0"), (1, "#7fb6ff")], 33, "AI SOLUTIONS ARCHITECT", "Aeneas Technologies", 27, "K-12 cybersecurity"),
  ("card-openai.svg", "oa", "OpenAI Student Collective: Campus Lead. Rutgers, inaugural class", [(0, "#ffffff"), (0.35, "#d7ddff"), (0.65, "#ffffff"), (1, "#c9f1ff")], 47, "CAMPUS LEAD", "OpenAI Student Collective", 23, "Rutgers, inaugural class"),
]
for fn, pid, label, tint, seed, kicker, name, nsize, sub in cards:
    d, b = scene(pid, 420, 150, 16, tint, seed, (0.0085, 0.038), 26, 128, 300, 5, 14, (190, 10, 410, 140), (0.95, 0.5, 0.7), spots=((370, 128, 10), (292, 14, 6)))
    texts = f'''<text x="26" y="48" font-size="10.5" font-weight="600" letter-spacing="2.6" fill="#9aa3b1">{kicker}</text>
    <text x="25" y="92" font-size="{nsize}" font-weight="300" letter-spacing="-0.3" fill="#f5f7fa">{name}</text>
    <text x="26" y="120" font-size="13.5" font-weight="400" fill="#a7aeba">{sub}</text>'''
    open(os.path.join(OUT, fn), "w").write(svg(420, 150, 16, None, None, d, b, texts, label=label))
print("ok")
