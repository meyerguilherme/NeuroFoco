"""Anima um vídeo em código: camadas (fundo + personagem recortado), parallax, respiração,
balanço na fala, efeitos por cena, legendas animadas e vozes. Uso: python animar.py v1-lucas"""
import json, sys, math, random, asyncio, subprocess, wave
from pathlib import Path
import numpy as np, edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from rembg import remove, new_session

W, H, FPS = 720, 1280, 30
NOME = sys.argv[1]; D = Path(NOME); TMP = D / "_tmp"; TMP.mkdir(exist_ok=True)
R = json.load(open("roteiros.json", encoding="utf-8")); CENAS = R["videos"][NOME]["cenas"]
VOZ = {"mae": ("pt-BR-FranciscaNeural", "+0Hz"), "prof": ("pt-BR-ThalitaNeural", "-5Hz"),
       "pai": ("pt-BR-AntonioNeural", "+0Hz"), "menino": ("pt-BR-AntonioNeural", "+55Hz"),
       "menina": ("pt-BR-ThalitaNeural", "+45Hz"), "crianca": ("pt-BR-ThalitaNeural", "+30Hz"),
       "colega": ("pt-BR-ThalitaNeural", "+15Hz"), "bia": ("pt-BR-ThalitaNeural", "+8Hz")}
F_BIG = "C:/Windows/Fonts/ariblk.ttf"
def fonte(n): return ImageFont.truetype(F_BIG, n)
def sh(*a): subprocess.run(a, check=True, capture_output=True)

async def tts(txt, quem, out):
    v, p = VOZ[quem]; await edge_tts.Communicate(txt, v, rate="+4%", pitch=p).save(str(out))

def audio_cena(i, c):
    partes = []
    for j, (quem, txt) in enumerate(c["falas"]):
        mp3 = TMP / f"{i}_{j}.mp3"; asyncio.run(tts(txt, quem, mp3)); partes.append(mp3)
    wav = TMP / f"{i}.wav"; lst = TMP / f"{i}.txt"
    sil = TMP / "sil.wav"
    if not sil.exists(): sh("ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.25", str(sil))
    conv = []
    for p in partes:
        w = p.with_suffix(".wav"); sh("ffmpeg", "-y", "-i", str(p), "-ar", "24000", "-ac", "1", str(w)); conv += [w, sil]
    lst.write_text("".join(f"file '{x.resolve().as_posix()}'\n" for x in [sil] + conv))
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "pcm_s16le", str(wav))
    with wave.open(str(wav)) as f: a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float); sr = f.getframerate()
    hop = sr // FPS; env = np.array([np.sqrt(np.mean(a[k:k+hop]**2)) if len(a[k:k+hop]) else 0 for k in range(0, len(a), hop)])
    env = env / (env.max() or 1); return wav, env

SESS = new_session("u2net")
def camadas(img):
    img = img.convert("RGB")
    s = max(W / img.width, H / img.height) * 1.18
    img = img.resize((int(img.width*s), int(img.height*s)), Image.LANCZOS)
    fg = remove(img, session=SESS)  # RGBA com o personagem
    m = fg.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6))
    bg = img.filter(ImageFilter.GaussianBlur(3))
    # preenche onde estava o personagem com versão bem desfocada (evita "fantasma" no parallax)
    bg = Image.composite(img.filter(ImageFilter.GaussianBlur(28)), bg, m)
    return bg, fg

def ease(t): return 1 - (1 - min(max(t, 0), 1)) ** 3
def colar(base, lay, s, dx, dy, rot=0, sy=1.0):
    w, h = int(lay.width*s), int(lay.height*s*sy)
    l = lay.resize((w, h), Image.BILINEAR)
    if rot: l = l.rotate(rot, Image.BILINEAR, expand=False)
    base.alpha_composite(l, (int((W-w)/2+dx), int((H-h)/2+dy - (h - lay.height*s)/2*0)))

def legenda(base, txt, t):
    if not txt: return
    k = ease(t / 0.35); sc = 0.6 + 0.4*k + 0.12*math.sin(min(t/0.35, 1)*math.pi)
    d = ImageDraw.Draw(base); n = 58
    while n > 26 and d.textlength(txt, font=fonte(n)) > (W-90)/1.12: n -= 2
    f = fonte(int(n*sc))
    bb = d.textbbox((0, 0), txt, font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    x, y = (W-tw)/2, H*0.70
    pad = 18; d.rounded_rectangle((x-pad, y-pad*0.6, x+tw+pad, y+th+pad*1.3), 20, fill=(250, 204, 21, int(235*k)))
    d.text((x, y), txt, font=f, fill=(10, 15, 31, int(255*k)))

CONF = [(random.random()*W, -random.random()*H, random.uniform(3, 7), random.choice([(239,68,68),(59,130,246),(250,204,21),(34,211,238),(255,255,255)]), random.uniform(0, 6)) for _ in range(140)]
def confete(base, t):
    d = ImageDraw.Draw(base)
    for x, y, v, cor, ph in CONF:
        yy = y + t*v*120; xx = x + 25*math.sin(t*3+ph)
        if 0 < yy < H: d.rectangle((xx, yy, xx+10, yy+16*abs(math.sin(t*5+ph))+3), fill=cor+(255,))

def cta(base, t):
    k = ease((t-0.3)/0.4); 
    if k <= 0: return
    d = ImageDraw.Draw(base); pul = 1 + 0.05*math.sin(t*7)
    f = fonte(int(64*pul)); txt = "Comente FOCO"
    bb = d.textbbox((0, 0), txt, font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    x, y = (W-tw)/2, H*0.13 + (1-k)*-200
    d.rounded_rectangle((x-30, y-22, x+tw+30, y+th+34), 40, fill=(250, 204, 21, 255))
    d.text((x, y), txt, font=f, fill=(10, 15, 31, 255))
    f2 = fonte(30); s = "que eu te mando na DM"; b2 = d.textbbox((0, 0), s, font=f2)
    d.text(((W-(b2[2]-b2[0]))/2, y+th+52), s, font=f2, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(10, 15, 31, 255))
    ay = H*0.88 + 18*math.sin(t*6); d.polygon([(W/2-34, ay), (W/2+34, ay), (W/2, ay+42)], fill=(250, 204, 21, 255))

def render():
    frames_dir = TMP / "frames"; frames_dir.mkdir(exist_ok=True)
    wavs, n = [], 0
    for i, c in enumerate(CENAS, 1):
        wav, env = audio_cena(i, c); wavs.append(wav)
        bg, fg = camadas(Image.open(D / f"{i}.jpg"))
        fx = c["fx"]; N = len(env) + 6; T = N / FPS
        if fx == "triste": bg = ImageEnhance.Color(bg).enhance(0.45)
        bg = bg.convert("RGBA")
        for f in range(N):
            t = f / FPS; p = f / N; fr = Image.new("RGBA", (W, H), (10, 15, 31, 255))
            e = env[min(f, len(env)-1)] if len(env) else 0
            z = 1.0 + 0.07*p; dxb = -18*p; dyf = 0
            if fx == "gancho": z += 0.35*(1-ease(t/0.6)); shk = 14*max(0, 1-t/0.7)
            else: shk = 0
            sx, sy_ = random.uniform(-shk, shk), random.uniform(-shk, shk)
            colar(fr, bg, z, dxb+sx, sy_)
            breath = 1 + 0.012*math.sin(t*2.4)
            bob = -10*e; rot = 1.3*math.sin(t*1.7) + 2.2*e*math.sin(t*9)
            zf = z*1.03 + 0.04*p
            if fx in ("feliz", "vitoria"): dyf = -abs(math.sin(t*4.2))*(22 if fx == "vitoria" else 9)
            if fx == "triste": dyf = 6*p; rot *= 0.4
            colar(fr, fg, zf, 30*p+sx*1.3, bob+dyf+sy_, rot, breath)
            if fx == "vitoria": confete(fr, t)
            if fx == "cta": cta(fr, t)
            else: legenda(fr, c["leg"], t - 0.15)
            if f < 4 and i > 1: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (4-f)/6)
            if fx == "gancho" and t < 0.12: fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 1-t/0.12)
            fr.convert("RGB").save(frames_dir / f"{n:05d}.jpg", quality=90); n += 1
        print("cena", i, round(T, 1), "s", flush=True)
    lst = TMP / "audios.txt"; lst.write_text("".join(f"file '{w.resolve().as_posix()}'\n" for w in wavs))
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), str(TMP / "audio.wav"))
    out = D / f"{NOME}.mp4"
    sh("ffmpeg", "-y", "-framerate", str(FPS), "-i", str(frames_dir / "%05d.jpg"), "-i", str(TMP / "audio.wav"),
       "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out))
    print("pronto", out)
render()
