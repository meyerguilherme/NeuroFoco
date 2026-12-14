"""Monta um Reel 1080x1920 a partir de videos/<nome>/roteiro.json.
Cada cena: imagem com zoom suave + narração (edge-tts) + legenda grande. Final com cartão da marca.
Uso: .venv/Scripts/python.exe videos/montar.py lucas
"""
import json, subprocess, sys, asyncio, pathlib
import edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = pathlib.Path(__file__).parent / sys.argv[1]
cfg = json.loads((BASE / "roteiro.json").read_text(encoding="utf-8"))
TMP = BASE / "_tmp"; TMP.mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
FONTE = "C:/Windows/Fonts/ariblk.ttf"
AZUL, SOL = (59, 130, 246), (250, 204, 21)

def sh(*a): subprocess.run(a, check=True, capture_output=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)

def legenda(txt, out):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONTE, 74)
    linhas, atual = [], ""
    for p in txt.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=f) > W - 160: linhas.append(atual); atual = p
        else: atual = t
    linhas.append(atual)
    y = H - 560 - len(linhas) * 92
    for l in linhas:
        w = d.textlength(l, font=f); x = (W - w) / 2
        d.rounded_rectangle([x - 28, y - 10, x + w + 28, y + 88], 22, fill=(10, 15, 31, 225))
        d.text((x, y), l, font=f, fill=SOL if "!" in txt or "10" in l else (255, 255, 255))
        y += 104
    img.save(out)

def cartao_final(out):
    img = Image.new("RGB", (W, H), (10, 15, 31)); d = ImageDraw.Draw(img)
    glow = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(glow).ellipse([140, 560, 940, 1360], fill=(30, 60, 140))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), .8); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONTE, 150); f2 = ImageFont.truetype(FONTE, 60)
    w1, w2 = d.textlength("neuro", font=f), d.textlength("foco", font=f); x = (W - w1 - w2 - 40) / 2
    d.text((x, 780), "neuro", font=f, fill=(245, 247, 251)); d.text((x + w1, 780), "foco", font=f, fill=(96, 165, 250))
    d.ellipse([x + w1 + w2 + 8, 905, x + w1 + w2 + 40, 937], fill=SOL)
    for i, l in enumerate(cfg["final"]):
        w = d.textlength(l, font=f2); d.text(((W - w) / 2, 1040 + i * 84), l, font=f2, fill=SOL if i == 0 else (200, 210, 230))
    # cordão de quebra-cabeça
    cores = [(59, 130, 246), (239, 68, 68), (250, 204, 21), (34, 211, 238)]
    for i in range(0, W, 90): d.rounded_rectangle([i + 4, 600, i + 86, 660], 12, fill=cores[(i // 90) % 4])
    f3 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
    t = "História fictícia inspirada em muitas famílias reais"; d.text(((W - d.textlength(t, font=f3)) / 2, 1700), t, font=f3, fill=(150, 160, 185))
    img.save(out)

async def falar(txt, out):
    await edge_tts.Communicate(txt, cfg.get("voz", "pt-BR-FranciscaNeural"), rate="+6%").save(str(out))

clipes = []
for i, c in enumerate(cfg["cenas"]):
    mp3, leg, mp4 = TMP / f"{i}.mp3", TMP / f"{i}.png", TMP / f"{i}.mp4"
    asyncio.run(falar(c["fala"], mp3)); legenda(c["legenda"], leg)
    d = dur(mp3) + 0.35; n = int(d * FPS)
    zoom = "min(zoom+0.0009,1.12)" if i % 2 == 0 else "if(eq(on,0),1.12,max(zoom-0.0009,1))"
    vf = (f"[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
          f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          f"fade=in:st=0:d=0.25[v];[v][1]overlay=0:0[o]")
    sh("ffmpeg", "-y", "-i", str(BASE / c["imagem"]), "-loop", "1", "-i", str(leg), "-i", str(mp3),
       "-filter_complex", vf, "-map", "[o]", "-map", "2:a", "-t", f"{d:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
       "-r", str(FPS), "-c:a", "aac", "-ar", "44100", "-af", "apad", str(mp4))
    clipes.append(mp4)

fim_png, fim = TMP / "fim.png", TMP / "fim.mp4"; cartao_final(fim_png)
mp3 = TMP / "fim.mp3"; asyncio.run(falar(cfg["fala_final"], mp3)); d = dur(mp3) + 0.8
sh("ffmpeg", "-y", "-loop", "1", "-i", str(fim_png), "-i", str(mp3), "-t", f"{d:.2f}", "-vf", "fade=in:st=0:d=0.3",
   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-ar", "44100", "-af", "apad", str(fim))
clipes.append(fim)

lista = TMP / "lista.txt"; lista.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clipes))
saida = BASE / f"{sys.argv[1]}-reel.mp4"
sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", str(saida))
print("ok", saida, f"{dur(saida):.1f}s")
