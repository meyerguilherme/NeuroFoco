"""Personagens vetoriais da turma NeuroFoco (SVG) + animações GSAP (piscar, falar, pular, acenar, chorar...)."""

P = {
    "lucas": dict(pele="#E8B48F", cabelo="#5A3A22", estilo="cachos", roupa="#3B82F6", adulto=False),
    "sofia": dict(pele="#C68863", cabelo="#2B1B14", estilo="trancas", roupa="#22C55E", adulto=False, fone="#FACC15"),
    "davi": dict(pele="#F1C9A5", cabelo="#3A2A1A", estilo="curto", roupa="#EF4444", adulto=False, oculos=True),
    "bia": dict(pele="#E0AC85", cabelo="#6B3F22", estilo="longo", roupa="#8B5CF6", adulto=False, fone="#22D3EE", alta=True),
    "mae": dict(pele="#D9A07A", cabelo="#2B1B14", estilo="longo", roupa="#EC4899", adulto=True),
    "pai": dict(pele="#C68863", cabelo="#1F1A17", estilo="curto", roupa="#0EA5E9", adulto=True, barba=True),
    "prof": dict(pele="#F1C9A5", cabelo="#8B5A2B", estilo="coque", roupa="#10B981", adulto=True, oculos=True),
    "coord": dict(pele="#B97A56", cabelo="#3A2A1A", estilo="coque", roupa="#F59E0B", adulto=True),
    "colega1": dict(pele="#F1C9A5", cabelo="#D97706", estilo="curto", roupa="#F97316", adulto=False),
    "colega2": dict(pele="#8D5A3B", cabelo="#1F1A17", estilo="cachos", roupa="#A855F7", adulto=False),
    "colega3": dict(pele="#E8B48F", cabelo="#3A2A1A", estilo="longo", roupa="#14B8A6", adulto=False),
}


def _cabelo_tras(c):
    h = c["cabelo"]
    if c["estilo"] == "longo":
        return f'<path d="M-118 -10 Q-130 150 -95 230 L95 230 Q130 150 118 -10 Z" fill="{h}"/>'
    if c["estilo"] == "trancas":
        return (f'<g fill="{h}"><circle cx="-125" cy="60" r="26"/><circle cx="-132" cy="105" r="23"/><circle cx="-136" cy="146" r="20"/>'
                f'<circle cx="125" cy="60" r="26"/><circle cx="132" cy="105" r="23"/><circle cx="136" cy="146" r="20"/></g>'
                f'<circle cx="-136" cy="172" r="10" fill="#EF4444"/><circle cx="136" cy="172" r="10" fill="#EF4444"/>')
    if c["estilo"] == "coque":
        return f'<circle cx="0" cy="-118" r="48" fill="{h}"/>'
    return ""


def _cabelo_frente(c):
    h = c["cabelo"]
    if c["estilo"] == "cachos":
        cs = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
                     [(-95, -30, 38), (-60, -75, 40), (-10, -92, 42), (42, -84, 40), (86, -50, 38), (105, 0, 30), (-108, 10, 28), (0, -60, 40)])
        return f'<g fill="{h}">{cs}</g>'
    if c["estilo"] == "curto":
        return f'<path d="M-112 10 Q-118 -95 0 -104 Q118 -95 112 10 Q60 -40 0 -45 Q-60 -40 -112 10 Z" fill="{h}"/>'
    # longo, trancas, coque: franja
    return f'<path d="M-115 20 Q-120 -100 0 -106 Q120 -100 115 20 Q100 -35 20 -52 Q-30 -20 -115 20 Z" fill="{h}"/>'


def svg(nome, pid):
    c = P[nome]
    ad = c["adulto"] or c.get("alta")
    corpo_h = 260 if ad else 200
    perna_h = 170 if ad else 120
    y0 = 205  # pescoço
    pe = c["pele"]
    roupa = c["roupa"]
    oc = ""
    if c.get("oculos"):
        oc = ('<g fill="none" stroke="#1B1F4A" stroke-width="7"><circle cx="-45" cy="35" r="34"/><circle cx="45" cy="35" r="34"/>'
              '<path d="M-11 35 L11 35"/></g>')
    fone = ""
    if c.get("fone"):
        fone = (f'<path d="M-118 30 Q-120 -130 0 -128 Q120 -130 118 30" fill="none" stroke="{c["fone"]}" stroke-width="20"/>'
                f'<rect x="-140" y="0" width="40" height="70" rx="18" fill="{c["fone"]}"/><rect x="100" y="0" width="40" height="70" rx="18" fill="{c["fone"]}"/>')
    barba = '<path d="M-80 70 Q0 165 80 70 Q60 125 0 132 Q-60 125 -80 70 Z" fill="#1F1A17" opacity=".85"/>' if c.get("barba") else ""
    perna = lambda x: f'<rect x="{x}" y="{y0 + corpo_h - 20}" width="46" height="{perna_h}" rx="20" fill="#1E293B"/><ellipse cx="{x + 26}" cy="{y0 + corpo_h - 20 + perna_h}" rx="38" ry="18" fill="#111827"/>'
    braco = lambda lado: (f'<g id="{pid}_b{lado}">'
                          f'<rect x="{-100 if lado == "E" else 56}" y="{y0 + 10}" width="44" height="{corpo_h * .72:.0f}" rx="22" fill="{roupa}"/>'
                          f'<circle cx="{-78 if lado == "E" else 78}" cy="{y0 + 10 + corpo_h * .72:.0f}" r="22" fill="{pe}"/></g>')
    return f'''<svg viewBox="-200 -190 400 {y0 + corpo_h + perna_h + 220}" xmlns="http://www.w3.org/2000/svg" style="overflow:visible;width:100%">
<defs><radialGradient id="{pid}_sh" cx="35%" cy="28%" r="75%"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient>
<linearGradient id="{pid}_lb" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient></defs>
<g id="{pid}_tudo">
 <ellipse cx="0" cy="{y0 + corpo_h + perna_h + 6}" rx="120" ry="18" fill="#00000033"/>
 {perna(-60)}{perna(14)}
 <g id="{pid}_tronco">
  {braco("E")}{braco("D")}
  <rect x="-80" y="{y0}" width="160" height="{corpo_h}" rx="60" fill="{roupa}"/>
  <rect x="-80" y="{y0}" width="160" height="{corpo_h}" rx="60" fill="url(#{pid}_lb)"/>
  <path d="M-30 {y0} Q0 {y0 + 40} 30 {y0}" fill="{pe}"/>
  <g id="{pid}_cab">
   {_cabelo_tras(c)}
   <circle cx="0" cy="40" r="118" fill="{pe}"/><circle cx="0" cy="40" r="118" fill="url(#{pid}_sh)"/>
   <ellipse cx="-118" cy="50" rx="18" ry="26" fill="{pe}"/><ellipse cx="118" cy="50" rx="18" ry="26" fill="{pe}"/>
   <g id="{pid}_olhos">
    <ellipse cx="-45" cy="35" rx="26" ry="30" fill="#fff"/><ellipse cx="45" cy="35" rx="26" ry="30" fill="#fff"/>
    <g id="{pid}_pup"><circle cx="-42" cy="40" r="16" fill="#1B1F4A"/><circle cx="48" cy="40" r="16" fill="#1B1F4A"/>
     <circle cx="-36" cy="33" r="6" fill="#fff"/><circle cx="54" cy="33" r="6" fill="#fff"/></g>
   </g>
   <g id="{pid}_sob">
    <path id="{pid}_sE" d="M-70 -5 Q-45 -18 -20 -8" stroke="#3A2416" stroke-width="9" fill="none" stroke-linecap="round"/>
    <path id="{pid}_sD" d="M20 -8 Q45 -18 70 -5" stroke="#3A2416" stroke-width="9" fill="none" stroke-linecap="round"/>
   </g>
   <ellipse cx="-72" cy="85" rx="20" ry="11" fill="#F472B6" opacity=".45"/><ellipse cx="72" cy="85" rx="20" ry="11" fill="#F472B6" opacity=".45"/>
   {barba}
   <g id="{pid}_bocaS"><path d="M-30 92 Q0 118 30 92" stroke="#7A2E1F" stroke-width="8" fill="none" stroke-linecap="round"/></g>
   <g id="{pid}_bocaT" opacity="0"><path d="M-28 108 Q0 88 28 108" stroke="#7A2E1F" stroke-width="8" fill="none" stroke-linecap="round"/></g>
   <g id="{pid}_bocaA" opacity="0"><ellipse cx="0" cy="102" rx="24" ry="20" fill="#7A2E1F"/><ellipse cx="0" cy="112" rx="13" ry="7" fill="#F87171"/></g>
   <g id="{pid}_lag" opacity="0"><path d="M-48 70 Q-52 90 -48 110" stroke="#7DD3FC" stroke-width="10" fill="none" stroke-linecap="round"/></g>
   {oc}{_cabelo_frente(c)}{fone}
  </g>
 </g>
</g></svg>'''


def anim(pid, dur, falas, acoes):
    """falas: lista de (inicio, fim) de cada palavra dita por este personagem.
    acoes: lista de (tempo, tipo, extra). Tipos: feliz, triste, susto, decidido, pula, acena, chora, olha, cabisbaixo, comemora."""
    J = []
    nome = pid.split("_")[0]
    c = next(P[k] for k in P if pid.endswith(k))
    ad = c["adulto"] or c.get("alta"); ch = 260 if ad else 200; ph = 170 if ad else 120; y0 = 205
    for g, o in [("bE", f"-78 {y0 + 30}"), ("bD", f"78 {y0 + 30}"), ("cab", "0 190"), ("olhos", "0 35"), ("bocaA", "0 100"),
                 ("sE", "-45 -10"), ("sD", "45 -10"), ("tronco", f"0 {y0 + ch}"), ("tudo", f"0 {y0 + ch + ph}"), ("sob", "0 0"), ("bocaS", "0 100")]:
        J.append(f'gsap.set("#{pid}_{g}",{{svgOrigin:"{o}"}});')
    # respiração e balanço contínuos
    J.append(f'tl.to("#{pid}_tronco",{{scaleY:1.025,duration:1.1,yoyo:true,repeat:{int(dur / 1.1)},ease:"sine.inOut"}},0);')
    J.append(f'tl.to("#{pid}_cab",{{rotation:3,duration:1.6,yoyo:true,repeat:{int(dur / 1.6)},ease:"sine.inOut"}},0);')
    # piscar
    t = 0.8
    while t < dur - .2:
        J.append(f'tl.to("#{pid}_olhos",{{scaleY:.08,duration:.06,yoyo:true,repeat:1}},{t:.2f});')
        t += 2.3 + (hash((pid, round(t))) % 10) / 10
    # falar: boca abre/fecha a cada palavra + cabeça acompanha
    for (s, e) in falas:
        d = max(.12, e - s)
        J.append(f'tl.set("#{pid}_bocaA",{{opacity:1}},{s:.2f});tl.set("#{pid}_bocaS",{{opacity:0}},{s:.2f});'
                 f'tl.fromTo("#{pid}_bocaA",{{scaleY:.3}},{{scaleY:1.1,duration:{d / 2:.2f},yoyo:true,repeat:1,ease:"sine.inOut"}},{s:.2f});'
                 f'tl.to("#{pid}_cab",{{y:-6,duration:{d / 2:.2f},yoyo:true,repeat:1}},{s:.2f});')
    if falas:
        # fecha a boca entre frases
        fins = [e for (s, e) in falas]
        for e in fins:
            J.append(f'tl.set("#{pid}_bocaA",{{opacity:0}},{e + .02:.2f});tl.set("#{pid}_bocaS",{{opacity:1}},{e + .02:.2f});')
        # reabre se a próxima palavra começar colada
        for (s, e) in falas:
            J.append(f'tl.set("#{pid}_bocaA",{{opacity:1}},{s + .03:.2f});tl.set("#{pid}_bocaS",{{opacity:0}},{s + .03:.2f});')
    for (t, tipo, *x) in acoes:
        if tipo == "triste":
            J.append(f'tl.to("#{pid}_sE",{{rotation:-18,duration:.3}},{t:.2f});tl.to("#{pid}_sD",{{rotation:18,duration:.3}},{t:.2f});'
                     f'tl.to("#{pid}_bocaS",{{opacity:0,duration:.1}},{t:.2f});tl.to("#{pid}_bocaT",{{opacity:1,duration:.1}},{t:.2f});'
                     f'tl.to("#{pid}_pup",{{y:10,duration:.4}},{t:.2f});')
        elif tipo == "cabisbaixo":
            J.append(f'tl.to("#{pid}_cab",{{rotation:-8,y:14,duration:.6,ease:"power2.out"}},{t:.2f});tl.to("#{pid}_tronco",{{scaleY:.95,duration:.6}},{t:.2f});')
        elif tipo == "susto":
            J.append(f'tl.to("#{pid}_olhos",{{scale:1.25,duration:.15,ease:"back.out(3)"}},{t:.2f});tl.to("#{pid}_sob",{{y:-14,duration:.15}},{t:.2f});'
                     f'tl.fromTo("#{pid}_tudo",{{x:-8}},{{x:8,duration:.05,yoyo:true,repeat:7}},{t:.2f});tl.set("#{pid}_tudo",{{x:0}},{t + .45:.2f});'
                     f'tl.to("#{pid}_bocaS",{{opacity:0,duration:.05}},{t:.2f});tl.to("#{pid}_bocaA",{{opacity:1,scaleY:1.2,duration:.1}},{t:.2f});')
        elif tipo == "feliz":
            J.append(f'tl.to("#{pid}_sE",{{rotation:8,y:-6,duration:.3}},{t:.2f});tl.to("#{pid}_sD",{{rotation:-8,y:-6,duration:.3}},{t:.2f});'
                     f'tl.to("#{pid}_bocaT",{{opacity:0,duration:.1}},{t:.2f});tl.to("#{pid}_bocaS",{{opacity:1,scale:1.2,duration:.2}},{t:.2f});'
                     f'tl.to("#{pid}_pup",{{y:0,duration:.3}},{t:.2f});tl.to("#{pid}_olhos",{{scale:1,duration:.2}},{t:.2f});tl.to("#{pid}_sob",{{y:0,duration:.2}},{t:.2f});'
                     f'tl.to("#{pid}_cab",{{rotation:0,y:0,duration:.3}},{t:.2f});tl.to("#{pid}_lag",{{opacity:0,duration:.2}},{t:.2f});')
        elif tipo == "decidido":
            J.append(f'tl.to("#{pid}_sE",{{rotation:14,duration:.25}},{t:.2f});tl.to("#{pid}_sD",{{rotation:-14,duration:.25}},{t:.2f});'
                     f'tl.to("#{pid}_bD",{{rotation:-150,duration:.4,ease:"back.out(2)"}},{t:.2f});tl.to("#{pid}_cab",{{rotation:0,y:0,duration:.3}},{t:.2f});'
                     f'tl.to("#{pid}_tronco",{{scaleY:1.04,duration:.3}},{t:.2f});tl.to("#{pid}_lag",{{opacity:0,duration:.2}},{t:.2f});'
                     f'tl.to("#{pid}_bocaT",{{opacity:0,duration:.1}},{t:.2f});tl.to("#{pid}_bocaS",{{opacity:1,duration:.1}},{t:.2f});')
        elif tipo == "chora":
            J.append(f'tl.to("#{pid}_lag",{{opacity:1,duration:.3}},{t:.2f});tl.fromTo("#{pid}_lag",{{y:-10}},{{y:40,duration:.9,repeat:{int(x[0] if x else 3)},ease:"power1.in"}},{t:.2f});')
        elif tipo == "pula":
            n = int(x[0]) if x else 3
            J.append(f'tl.to("#{pid}_tudo",{{y:-90,duration:.22,yoyo:true,repeat:{n * 2 - 1},ease:"power2.out"}},{t:.2f});'
                     f'tl.to("#{pid}_bE",{{rotation:150,duration:.2}},{t:.2f});tl.to("#{pid}_bD",{{rotation:-150,duration:.2}},{t:.2f});')
        elif tipo == "acena":
            J.append(f'tl.to("#{pid}_bD",{{rotation:-140,duration:.25}},{t:.2f});tl.to("#{pid}_bD",{{rotation:-110,duration:.18,yoyo:true,repeat:7}},{t + .25:.2f});')
        elif tipo == "olha":
            J.append(f'tl.to("#{pid}_pup",{{x:{x[0] if x else 14},y:{x[1] if len(x) > 1 else -8},duration:.35}},{t:.2f});')
        elif tipo == "aponta":
            J.append(f'tl.to("#{pid}_bD",{{rotation:-75,duration:.2}},{t:.2f});tl.to("#{pid}_tudo",{{y:-20,duration:.15,yoyo:true,repeat:9}},{t:.2f});')
        elif tipo == "abraco":
            J.append(f'tl.to("#{pid}_bE",{{rotation:-60,duration:.4}},{t:.2f});tl.to("#{pid}_bD",{{rotation:60,duration:.4}},{t:.2f});')
    return "\n".join(J)
