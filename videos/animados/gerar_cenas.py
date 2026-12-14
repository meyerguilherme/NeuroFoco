import json, subprocess, re, sys, urllib.request
from pathlib import Path
R = json.load(open("roteiros.json", encoding="utf-8"))
for nome, v in R["videos"].items():
    d = Path(nome); d.mkdir(exist_ok=True)
    for i, c in enumerate(v["cenas"], 1):
        out = d / f"{i}.jpg"
        if out.exists(): continue
        p = R["estilo"] + ", " + c["p"]
        r = subprocess.run(["higgsfield.cmd", "generate", "create", "z_image", "--prompt", p, "--aspect_ratio", "9:16", "--wait"], capture_output=True, text=True, encoding="utf-8")
        urls = re.findall(r"https://\S+\.(?:png|jpg|jpeg|webp)", r.stdout + r.stderr)
        if not urls: print("FALHOU", out, (r.stdout + r.stderr)[-300:]); continue
        urllib.request.urlretrieve(urls[-1], out); print("ok", out)
