"""Motor de Reels animados do NeuroFoco (HyperFrames).
Receita JSON -> vozes com tempo de cada palavra (edge-tts) -> index.html animado (GSAP) -> MP4.
uso: python montar.py receitas/v1-lucas.json [--sem-render]"""
import json, sys, asyncio, subprocess, shutil, html, os, random
from pathlib import Path
import edge_tts
from personagens import svg, anim, P

AQUI = Path(__file__).parent
CLI = Path.home() / ".claude/skills/hyperframes/scripts/plugin-cli.mjs"
VOZ = {"mae": ("pt-BR-FranciscaNeural", "+0Hz"), "prof": ("pt-BR-ThalitaNeural", "-6Hz"), "coord": ("pt-BR-FranciscaNeural", "-8Hz"),
       "pai": ("pt-BR-AntonioNeural", "+0Hz"), "lucas": ("pt-BR-AntonioNeural", "+60Hz"), "davi": ("pt-BR-AntonioNeural", "+50Hz"),
       "sofia": ("pt-BR-ThalitaNeural", "+45Hz"), "bia": ("pt-BR-ThalitaNeural", "+8Hz"), "colega1": ("pt-BR-AntonioNeural", "+70Hz"),
       "colega2": ("pt-BR-ThalitaNeural", "+30Hz"), "colega3": ("pt-BR-ThalitaNeural", "+20Hz"), "narra": ("pt-BR-FranciscaNeural", "+0Hz")}
esc = lambda s: html.escape(str(s))
f = lambda x: f"{x:.2f}"
def sh(*a): subprocess.run([str(x) for x in a], check=True, capture_output=True)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


async def tts(txt, quem, mp3):
    v, p = VOZ[quem]
    com = edge_tts.Communicate(txt, v, rate="+16%", pitch=p, boundary="WordBoundary")
    pal = []
    with open(mp3, "wb") as fh:
        async for ch in com.stream():
            if ch["type"] == "audio": fh.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7; pal.append({"t": ch["text"], "s": s, "e": s + ch["duration"] / 1e7})
    return pal


EL = {"mae": "ohZOfA9iwlZ5nOsoY7LB", "narra": "ohZOfA9iwlZ5nOsoY7LB"}  # Roberta (ElevenLabs)
def _chave():
    p = Path.home() / "TypeMySite/reels/robo/.env"
    if os.environ.get("ELEVENLABS_API_KEY"): return os.environ["ELEVENLABS_API_KEY"]
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if l.startswith("ELEVENLABS_API_KEY="): return l.split("=", 1)[1].strip()
EL_KEY = _chave()


def el_tts(txt, mp3):
    import urllib.request, base64
    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{EL['mae']}/with-timestamps", method="POST",
        data=json.dumps({"text": txt, "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": .45, "similarity_boost": .8, "style": .35, "use_speaker_boost": True, "speed": 1.12}}).encode(),
        headers={"xi-api-key": EL_KEY, "Content-Type": "application/json"})
    j = json.load(urllib.request.urlopen(rq))
    Path(mp3).write_bytes(base64.b64decode(j["audio_base64"]))
    a, W, c = j["alignment"], [], None
    for i, ch in enumerate(a["characters"]):
        if ch.isspace():
            if c: W.append(c); c = None
            continue
        if not c: c = {"t": "", "s": a["character_start_times_seconds"][i]}
        c["t"] += ch; c["e"] = a["character_end_times_seconds"][i]
    if c: W.append(c)
    return W


def vozes(R, dirA):
    """Gera cada fala, junta tudo num narracao.wav e devolve tempos globais."""
    t, partes, cenas = 0.12, [], []
    sil = dirA / "sil.wav"
    sh("ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.12", sil)
    partes.append(sil)
    for i, c in enumerate(R["cenas"]):
        ini, falas = t, []
        for j, (quem, txt) in enumerate(c["falas"]):
            mp3 = dirA / f"f{i}_{j}.mp3"
            pal = el_tts(txt, mp3) if quem in EL and EL_KEY else asyncio.run(tts(txt, quem, mp3))
            wav = mp3.with_suffix(".wav"); sh("ffmpeg", "-y", "-i", mp3, "-ar", "24000", "-ac", "1", wav)
            d = dur(wav)
            falas.append({"quem": quem, "txt": txt, "s": t, "e": t + d, "pal": [{**p, "s": p["s"] + t, "e": p["e"] + t} for p in pal]})
            partes += [wav, sil]; t += d + .12
        extra = c.get("pausa", .15)
        if extra > 0:
            ps = dirA / f"p{i}.wav"; sh("ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{extra}", ps); partes.append(ps); t += extra
        cenas.append({"s": ini - (0.12 if i == 0 else .1), "e": t - .1, "falas": falas})
    cenas[0]["s"] = 0
    for i in range(len(cenas) - 1): cenas[i]["e"] = cenas[i + 1]["s"]
    lst = dirA / "lista.txt"; lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in partes))
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "libmp3lame", "-q:a", "2", dirA / "narracao.mp3")
    cenas[-1]["e"] = t + .3
    return cenas, t + .3


# ---------------- cenários (fundo) ----------------
def cenario(nome, i, s, d):
    B = {
        "diretoria": "linear-gradient(#3B1D2A,#1E1024)",
        "sala": "linear-gradient(#FDE7C8,#F8D3A0)",
        "recreio": "linear-gradient(#7DD3FC,#BAE6FD 55%,#86EFAC 55%,#4ADE80)",
        "noite": "linear-gradient(#0B1340,#1E1B4B)",
        "estudo": "linear-gradient(#FEF3C7,#FDE68A)",
        "casa": "linear-gradient(#E0E7FF,#C7D2FE)",
        "corredor": "linear-gradient(#CBD5E1,#94A3B8)",
        "quarto": "linear-gradient(#312E81,#4C1D95)",
        "silencio": "linear-gradient(#DCFCE7,#BBF7D0)",
        "marca": "radial-gradient(900px 900px at 50% 30%,#1D3A8A,#0A0F1F 70%)",
    }[nome]
    x = ""
    if nome == "sala":
        x = ('<div class="lousa"><span>2 + 3 = ?</span></div><div class="janela"><div class="ceu"></div></div>'
             '<div class="chao" style="background:#C08457"></div>')
    elif nome == "diretoria":
        x = '<div class="quadro">DIRETORIA</div><div class="chao" style="background:#2A1520"></div>'
    elif nome == "recreio":
        x = f'<div class="sol" id="sol{i}"></div><div class="arv"></div><div class="banco"></div>'
    elif nome in ("noite", "quarto"):
        x = f'<div class="lua"></div>' + "".join(f'<i class="est" id="e{i}_{k}" style="left:{random.randint(40, 1040)}px;top:{random.randint(40, 700)}px"></i>' for k in range(26)) + \
            f'<div class="quente" id="q{i}"></div><div class="chao" style="background:#0F0A2E"></div>'
    elif nome == "estudo":
        x = '<div class="chao" style="background:#B45309"></div>'
    elif nome in ("casa", "silencio"):
        x = '<div class="sofa"></div><div class="chao" style="background:#A5B4FC"></div>' if nome == "casa" else '<div class="chao" style="background:#86EFAC"></div>'
    elif nome == "corredor":
        x = '<div class="armarios"></div><div class="chao" style="background:#64748B"></div>'
    elif nome == "marca":
        x = '<div class="pecas"></div>'
    return f'<div id="bg{i}" class="bg clip" style="background:{B}" data-start="{f(s)}" data-duration="{f(d)}" data-track-index="0">{x}</div>'


def cenario_anim(nome, i, s, d, c):
    J = [f'tl.fromTo("#bg{i}",{{scale:1.12,rotationY:-6,rotationX:3}},{{scale:1.02,rotationY:6,rotationX:-2,duration:{f(d)},ease:"sine.inOut"}},{f(s)});']
    if nome == "recreio": J.append(f'tl.to("#sol{i}",{{rotation:180,duration:{f(d)},ease:"none"}},{f(s)});')
    if nome in ("noite", "quarto"):
        for k in range(26): J.append(f'tl.to("#e{i}_{k}",{{opacity:.2,duration:.5,yoyo:true,repeat:{int(d)},delay:{random.random():.2f}}},{f(s)});')
        if c.get("virada"): J.append(f'tl.to("#q{i}",{{opacity:1,duration:1.2}},{f(s + d * c["virada"])});')
    return "\n".join(J)


# ---------------- objetos animados ----------------
def prop(p, i, s, d, c):
    """Devolve (html, js) do objeto animado da cena."""
    k, id_ = p["tipo"], f"p{i}_{p['tipo']}"
    E, B = '"expo.out"', '"back.out(2.4)"'
    at = lambda fr: f(s + d * fr)
    if k == "bilhete":
        h = f'<div id="{id_}" class="papel" style="left:300px;top:640px;transform:rotate(-6deg)"><b>BILHETE DA ESCOLA</b><i></i><i></i><i style="width:60%"></i><u>{esc(p.get("texto", "Ele não presta atenção."))}</u></div>'
        j = f'tl.from("#{id_}",{{y:-1200,rotation:-40,duration:.45,ease:"power3.in"}},{f(s + .05)});tl.fromTo("#cam",{{x:-26}},{{x:26,duration:.05,yoyo:true,repeat:7}},{f(s + .5)});tl.set("#cam",{{x:0}},{f(s + .9)});'
        return h, j
    if k == "passaro":
        h = f'<div id="{id_}" class="emo" style="left:-160px;top:330px;font-size:110px">🐦</div>'
        return h, f'tl.to("#{id_}",{{x:1400,duration:{f(d * .9)},ease:"none"}},{f(s + .2)});tl.to("#{id_}",{{y:-60,duration:.35,yoyo:true,repeat:{int(d / .35)}}},{f(s + .2)});'
    if k == "lapis":
        h = f'<div id="{id_}" class="emo" style="left:{p.get("x", 640)}px;top:{p.get("y", 1080)}px;font-size:100px">✏️</div>'
        return h, f'tl.to("#{id_}",{{rotation:1080,duration:{f(d)},ease:"none"}},{f(s)});'
    if k == "pensa":
        h = "".join(f'<div id="{id_}{n}" class="bolha" style="left:{560 + n * 70}px;top:{860 - n * 120}px;width:{60 + n * 40}px;height:{60 + n * 40}px">{"?" if n == 2 else ""}</div>' for n in range(3))
        return h, "".join(f'tl.from("#{id_}{n}",{{scale:0,duration:.35,ease:{B}}},{at(.15 + n * .12)});tl.to("#{id_}{n}",{{y:-20,duration:.8,yoyo:true,repeat:5,ease:"sine.inOut"}},{at(.3 + n * .12)});' for n in range(3))
    if k == "balões":
        h, j = "", ""
        for n, (txt, x, y) in enumerate(p["itens"]):
            h += f'<div id="{id_}{n}" class="balao" style="left:{x}px;top:{y}px">{esc(txt)}</div>'
            j += f'tl.from("#{id_}{n}",{{scale:0,rotation:{-20 if n % 2 else 20},duration:.3,ease:{B}}},{at(.08 + n * .14)});tl.to("#{id_}{n}",{{scale:1.08,duration:.25,yoyo:true,repeat:5}},{at(.3 + n * .14)});'
        return h, j
    if k == "timer":
        h = (f'<div id="{id_}" class="timer" style="left:{p.get("x", 620)}px;top:{p.get("y", 560)}px"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="84" fill="#fff" stroke="#E2E8F0" stroke-width="22"/>'
             f'<circle id="{id_}r" cx="100" cy="100" r="84" fill="none" stroke="#3B82F6" stroke-width="22" stroke-dasharray="528" stroke-dashoffset="0" transform="rotate(-90 100 100)" stroke-linecap="round"/></svg><b id="{id_}n">12:00</b></div>')
        j = (f'tl.from("#{id_}",{{scale:0,rotation:-90,duration:.45,ease:{B}}},{at(.05)});tl.to("#{id_}r",{{attr:{{"stroke-dashoffset":500}},duration:{f(d * .85)},ease:"none"}},{at(.1)});'
             f'const o{id_}={{v:720}};tl.to(o{id_},{{v:0,duration:{f(d * .85)},ease:"none",onUpdate(){{const m=Math.floor(o{id_}.v/60),s=Math.floor(o{id_}.v%60);document.getElementById("{id_}n").textContent=m+":"+String(s).padStart(2,"0")}}}},{at(.1)});')
        return h, j
    if k == "checklist":
        h = f'<div id="{id_}" class="check" style="left:{p.get("x", 80)}px;top:{p.get("y", 560)}px">' + "".join(
            f'<div class="it"><i id="{id_}c{n}"></i><span id="{id_}t{n}">{esc(t)}</span></div>' for n, t in enumerate(p["itens"])) + "</div>"
        j = f'tl.from("#{id_}",{{x:-700,duration:.45,ease:{E}}},{at(.05)});' + "".join(
            f'tl.to("#{id_}c{n}",{{backgroundColor:"#22C55E",scale:1.25,duration:.2,ease:{B}}},{at(.3 + n * .2)});tl.set("#{id_}c{n}",{{innerHTML:"✓"}},{at(.3 + n * .2)});'
            f'tl.to("#{id_}t{n}",{{color:"#94A3B8",textDecoration:"line-through",duration:.2}},{at(.3 + n * .2)});' for n in range(len(p["itens"])))
        return h, j
    if k == "prova":
        nota, cor = p.get("nota", "10"), p.get("cor", "#16A34A")
        h = f'<div id="{id_}" class="papel prova" style="left:{p.get("x", 330)}px;top:{p.get("y", 560)}px"><b>PROVA · {esc(p.get("materia", "Matemática"))}</b><i></i><i></i><i style="width:70%"></i><em id="{id_}n" style="color:{cor};border-color:{cor}">{esc(nota)}</em></div>'
        j = f'tl.from("#{id_}",{{y:900,rotation:25,duration:.5,ease:{E}}},{at(.02)});tl.from("#{id_}n",{{scale:4,opacity:0,rotation:-30,duration:.3,ease:"power4.in"}},{at(.25)});tl.fromTo("#cam",{{y:-14}},{{y:14,duration:.05,yoyo:true,repeat:5}},{at(.25) if False else f(s + d * .25 + .3)});tl.set("#cam",{{y:0}},{f(s + d * .25 + .6)});'
        if p.get("treme"): j += f'tl.to("#{id_}",{{rotation:-3,duration:.06,yoyo:true,repeat:{int(d * 8)}}},{at(.4)});'
        return h, j
    if k == "boletim":
        mats = p["materias"]
        h = f'<div id="{id_}" class="bol" style="left:150px;top:420px"><b>BOLETIM</b>' + "".join(
            f'<div class="ln"><span>{esc(m)}</span><em id="{id_}n{n}" style="color:#DC2626">{a:.1f}</em></div>' for n, (m, a, b) in enumerate(mats)) + \
            f'<div id="{id_}st" class="carimbo">APROVADO ★</div></div>'
        j = f'tl.from("#{id_}",{{y:1000,rotation:10,duration:.5,ease:{E}}},{at(.02)});'
        for n, (m, a, b) in enumerate(mats):
            j += (f'const b{id_}{n}={{v:{a}}};tl.to(b{id_}{n},{{v:{b},duration:.7,ease:"power2.out",onUpdate(){{const e=document.getElementById("{id_}n{n}");e.textContent=b{id_}{n}.v.toFixed(1);e.style.color=b{id_}{n}.v>=7?"#16A34A":"#DC2626"}}}},{at(.25 + n * .07)});')
        j += f'tl.from("#{id_}st",{{scale:4,opacity:0,rotation:-40,duration:.3,ease:"power4.in"}},{at(.75)});'
        return h, j
    if k == "confete":
        cores = ["#EF4444", "#3B82F6", "#FACC15", "#22D3EE", "#A855F7", "#fff"]
        h, j = "", ""
        for n in range(60):
            x = random.randint(0, 1080)
            h += f'<i id="{id_}{n}" class="conf" style="left:{x}px;top:-60px;background:{random.choice(cores)}"></i>'
            j += f'tl.to("#{id_}{n}",{{y:{random.randint(1500, 2100)},x:"+={random.randint(-200, 200)}",rotation:{random.randint(-720, 720)},duration:{random.uniform(1.8, 3):.2f},ease:"power1.in"}},{f(s + p.get("em", .3) * d + random.random() * .6)});'
        return h, j
    if k == "emojis":  # objetos que pulam pra dentro, um a um (dinossauros, planetas, cartões...)
        h, j = "", ""
        for n, (e, x, y, tam) in enumerate(p["itens"]):
            h += f'<div id="{id_}{n}" class="emo" style="left:{x}px;top:{y}px;font-size:{tam}px">{e}</div>'
            j += f'tl.from("#{id_}{n}",{{scale:0,y:"+=120",rotation:-30,duration:.4,ease:{B}}},{at(p.get("de", .1) + n * p.get("passo", .1))});'
            j += f'tl.to("#{id_}{n}",{{y:"-=18",duration:.5,yoyo:true,repeat:{max(1, int(d))},ease:"sine.inOut"}},{at(p.get("de", .1) + n * p.get("passo", .1) + .1)});'
        if p.get("contador"):
            h += f'<div id="{id_}cnt" class="contador" style="left:{p["contador"][0]}px;top:{p["contador"][1]}px">0</div>'
            for n in range(len(p["itens"])):
                j += f'tl.set("#{id_}cnt",{{innerHTML:"{n + 1}"}},{at(p.get("de", .1) + n * p.get("passo", .1))});tl.fromTo("#{id_}cnt",{{scale:1.5}},{{scale:1,duration:.25,ease:{B}}},{at(p.get("de", .1) + n * p.get("passo", .1))});'
        return h, j
    if k == "orbita":
        h = f'<div id="{id_}" class="orb" style="left:{p.get("x", 540)}px;top:{p.get("y", 640)}px"><div class="emo" style="font-size:180px;left:-90px;top:-100px">🪐</div><div id="{id_}l" class="lua2">🌙</div></div>'
        return h, f'tl.from("#{id_}",{{scale:0,duration:.5,ease:{B}}},{at(.05)});tl.to("#{id_}l",{{rotation:720,duration:{f(d)},ease:"none"}},{at(.05)});'
    if k == "letras":
        h, j = "", ""
        for n, ch in enumerate("ABDPQBDGMWNEFS"):
            x, y = random.randint(120, 900), random.randint(380, 1000)
            h += f'<div id="{id_}{n}" class="letra" style="left:{x}px;top:{y}px">{ch}</div>'
            j += f'tl.from("#{id_}{n}",{{scale:0,duration:.3}},{at(.05 + n * .03)});tl.to("#{id_}{n}",{{rotation:{random.choice([-1, 1]) * random.randint(180, 540)},x:"+={random.randint(-160, 160)}",y:"+={random.randint(-140, 140)}",duration:{f(d * .9)},ease:"sine.inOut"}},{at(.05)});'
        return h, j
    if k == "carta":
        h = f'<div id="{id_}" class="emo" style="left:260px;top:880px;font-size:150px">✉️</div>'
        return h, f'tl.from("#{id_}",{{scale:0,duration:.3,ease:{B}}},{at(.05)});tl.to("#{id_}",{{x:400,y:-80,rotation:15,duration:.9,ease:"power2.inOut"}},{at(.35)});tl.to("#{id_}",{{scale:1.3,duration:.2,yoyo:true,repeat:1}},{at(.35) if False else f(s + d * .35 + .9)});'
    if k == "notebook":
        h = (f'<div id="{id_}" class="note" style="left:260px;top:560px"><div class="tela"><span id="{id_}t">Resultado final…</span><b id="{id_}a">APROVADA ✓</b></div><div class="base"></div></div>')
        return h, (f'tl.from("#{id_}",{{y:600,duration:.45,ease:{E}}},{at(.02)});tl.to("#{id_}t",{{opacity:0,duration:.1}},{at(.3)});'
                   f'tl.from("#{id_}a",{{scale:3,opacity:0,duration:.3,ease:"power4.in"}},{at(.3)});')
    if k == "lista":
        nomes = p["nomes"]
        h = f'<div id="{id_}" class="papel lista" style="left:{p.get("x", 560)}px;top:{p.get("y", 420)}px"><b>REPROVADOS</b>' + "".join(
            f'<div id="{id_}n{n}" class="nm">{esc(nm)}</div>' for n, nm in enumerate(nomes)) + "</div>"
        alvo = nomes.index(p["alvo"])
        return h, f'tl.from("#{id_}",{{scale:.5,opacity:0,duration:.35,ease:{B}}},{at(.02)});tl.to("#{id_}n{alvo}",{{backgroundColor:"#FACC15",scale:1.15,duration:.25,ease:{B}}},{at(.3)});'
    if k == "agenda":
        cards = p["itens"]
        h = f'<div id="{id_}" class="agenda" style="top:{p.get("y", 520)}px">' + "".join(
            f'<div id="{id_}c{n}" class="card"><span>{e}</span><small>{esc(t)}</small></div>' for n, (e, t) in enumerate(cards)) + "</div>"
        j = f'tl.from("#{id_}",{{y:-500,duration:.4,ease:{E}}},{at(.02)});' + "".join(f'tl.from("#{id_}c{n}",{{scale:0,rotation:-20,duration:.35,ease:{B}}},{at(.15 + n * .15)});' for n in range(len(cards)))
        if p.get("tira") is not None:
            j += f'tl.to("#{id_}c{p["tira"]}",{{y:-260,rotation:-18,opacity:0,duration:.5,ease:"power2.in"}},{at(.65)});'
        return h, j
    if k == "ondas":  # silêncio/calma
        h = "".join(f'<div id="{id_}{n}" class="onda" style="left:{540 - 150 - n * 90}px;top:{560 - n * 90}px;width:{300 + n * 180}px;height:{300 + n * 180}px"></div>' for n in range(3))
        return h, "".join(f'tl.fromTo("#{id_}{n}",{{scale:.6,opacity:.8}},{{scale:1.3,opacity:0,duration:1.6,repeat:{int(d / 1.6)},ease:"sine.out"}},{at(.05 + n * .15)});' for n in range(3))
    if k == "cta":
        pal = p.get("palavra", "FOCO")
        h = (f'<div id="{id_}" class="igc"><div class="igh"><div class="pp"><i>n</i></div><div><b>neurofoco.aprende</b><small>Estudo leve para crianças neurodivergentes</small></div><div class="fol" id="{id_}f">Seguir</div></div>'
             f'<div class="cm">💬 <span class="typed">' + "".join(f'<b class="tc" id="{id_}t{n}">{ch}</b>' for n, ch in enumerate(pal)) + '</span><span class="pub">Publicar</span></div>'
             f'<div class="dmr" id="{id_}d">📩 <i>Te mandei o link no direct ✅</i></div></div>')
        j = (f'tl.from("#{id_}",{{y:-700,duration:.5,ease:{E}}},{at(.02)});'
             + "".join(f'tl.set("#{id_}t{n}",{{opacity:1}},{f(s + d * .35 + n * .09)});' for n in range(len(pal)))
             + f'tl.to("#{id_}f",{{backgroundColor:"#EFEFEF",color:"#111",duration:.15}},{at(.2)});tl.set("#{id_}f",{{innerHTML:"Seguindo"}},{at(.2)});'
             f'tl.from("#{id_}d",{{y:40,opacity:0,duration:.35,ease:{E}}},{at(.6)});')
        return h, j
    return "", ""


def legendas(cenas):
    """Legenda palavra por palavra, em blocos de até 3 palavras."""
    H, J = [], []
    n = 0
    for c in cenas:
        for fa in c["falas"]:
            pal = fa["pal"]
            for k in range(0, len(pal), 3):
                bloco = pal[k:k + 3]
                s, e = bloco[0]["s"], (pal[k + 3]["s"] if k + 3 < len(pal) else fa["e"] + .1)
                ws = "".join(f'<span id="w{n}_{m}">{esc(w["t"])}</span> ' for m, w in enumerate(bloco))
                H.append(f'<div id="lg{n}" class="leg clip" data-start="{f(s)}" data-duration="{f(max(.2, e - s))}" data-track-index="7">{ws}</div>')
                for m, w in enumerate(bloco):
                    J.append(f'tl.from("#w{n}_{m}",{{y:40,opacity:0,filter:"blur(12px)",duration:.26,ease:"power3.out"}},{f(w["s"])});'
                             f'tl.to("#w{n}_{m}",{{color:"#FACC15",duration:.05}},{f(w["s"])});tl.to("#w{n}_{m}",{{color:"#fff",duration:.1}},{f(w["e"])});')
                n += 1
    return "\n".join(H), "\n".join(J)


CSS = open(AQUI / "estilo.css", encoding="utf-8").read()


def montar(rec):
    R = json.load(open(rec, encoding="utf-8"))
    random.seed(R["id"])
    out = AQUI.parent / "animados" / R["id"]
    proj = out / "projeto"; A = proj / "assets"
    A.mkdir(parents=True, exist_ok=True)
    for s in ["whoosh", "pop", "stamp", "click", "notif", "impacto", "musica"]: shutil.copy(AQUI / f"{s}.mp3", A / f"{s}.mp3")
    tmp = out / "_tmp"; tmp.mkdir(exist_ok=True)
    cenas, DUR = vozes(R, tmp)
    shutil.copy(tmp / "narracao.mp3", A / "narracao.mp3")
    HB, HS, J, SFX = [], [], [], []
    for i, (c, t) in enumerate(zip(R["cenas"], cenas)):
        s, d = t["s"], t["e"] - t["s"]
        HB.append(cenario(c["cenario"], i, s, d))
        J.append(cenario_anim(c["cenario"], i, s, d, c))
        inner = []
        for p in c.get("props", []):
            h, j = prop(p, i, s, d, c); inner.append(h); J.append(j)
        # personagens
        pers = c.get("pers", [])
        for nome, x, esc_ in pers:
            pid = f"c{i}{nome}"
            larg = 400 * esc_
            inner.append(f'<div class="pers" id="w{pid}" style="left:{x - larg / 2:.0f}px;width:{larg:.0f}px">{svg(nome, pid)}</div>')
            falas = [(w["s"], w["e"]) for fa in t["falas"] if fa["quem"] == nome for w in fa["pal"]]
            acoes = [(s + a[1] * d if a[1] < 1 else s + a[1] - 1, *a[2:]) for a in c.get("acoes", []) if a[0] == nome]
            # converte: a = [nome, fração, tipo, extra...]
            acoes = [(s + a[1] * d, a[2], *a[3:]) for a in c.get("acoes", []) if a[0] == nome]
            J.append(anim(pid, d, falas, acoes).replace("tl.to(", "tl.to(").replace(",0);", f",{f(s)});"))
            J.append(f'tl.from("#w{pid}",{{y:700,rotationY:75,z:-400,duration:.42,ease:"expo.out"}},{f(s + .05 + pers.index([nome, x, esc_]) * .08)});')
        if c.get("titulo"):
            ws = c["titulo"].split()
            inner.append('<div class="tit">' + "".join(f'<span id="t{i}_{k}">{esc(w)}</span> ' for k, w in enumerate(ws)) + "</div>")
            J.append("".join(f'tl.from("#t{i}_{k}",{{y:90,z:300,rotationX:-70,opacity:0,filter:"blur(16px)",duration:.3,ease:"power3.out"}},{f(s + .02 + k * .07)});' for k in range(len(ws))))
            SFX += [(s + .02, "impacto", .7)]
        HS.append(f'<div id="sc{i}" class="sc clip" data-start="{f(s)}" data-duration="{f(d)}" data-track-index="2">{"".join(inner)}</div>')
        if i:
            SFX.append((s - .05, "whoosh", .35))
            J.append(f'tl.from("#sc{i}",{{rotationY:-35,x:300,z:-500,opacity:0,duration:.32,ease:"power3.out"}},{f(s)});')
        tps = [p["tipo"] for p in c.get("props", [])]
        if any(x in tps for x in ("prova", "boletim", "bilhete")): SFX.append((s + .3, "impacto", .6))
        if "confete" in tps or "cta" in tps: SFX.append((s + .3, "pop", .6))
        if "cta" in tps: SFX += [(s + d * .2, "click", .8), (s + d * .6, "notif", .7)]
    LH, LJ = legendas(cenas)
    sfx = "\n".join(f'<audio id="sx{k}" src="assets/{n}.mp3" data-start="{f(max(0, t))}" data-duration="1" data-volume="{v}" data-track-index="{30 + k}"></audio>' for k, (t, n, v) in enumerate(SFX))
    body = "\n".join(HB + HS)
    js = "\n".join(J)
    doc = f'''<!doctype html><html lang="pt-BR"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{f(DUR)}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="1">
{body}
</div>
{LH}
<div id="prog" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="8"></div>
<div id="marca" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="9">@neurofoco.aprende</div>
<audio id="narr" src="assets/narracao.mp3" data-start="0" data-duration="{f(DUR)}" data-volume="1" data-track-index="20"></audio>
<audio id="music" src="assets/musica.mp3" data-start="0" data-duration="{f(DUR)}" data-volume="0.12" data-fade-out="1.5" data-track-index="21"></audio>
{sfx}
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{f(DUR)},ease:"none"}},0);
{js}
{LJ}
window.__timelines["main"]=tl;tl.seek(0);
</script></body></html>'''
    (proj / "index.html").write_text(doc, encoding="utf-8")
    (proj / "hyperframes.json").write_text('{"paths":{"assets":"assets"},"authoringSkill":"hyperframes"}')
    print("html ok", round(DUR, 1), "s")
    if "--sem-render" not in sys.argv:
        mp4 = out / f"{R['id']}.mp4"
        r = subprocess.run(["node", str(CLI), "render", "--output", str(mp4)], cwd=proj, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(r.stdout[-800:], r.stderr[-800:])
        print("pronto", mp4, mp4.exists())


if __name__ == "__main__":
    montar(sys.argv[1])
