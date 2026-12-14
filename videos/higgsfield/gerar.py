import subprocess, re, urllib.request
from pathlib import Path
E = "Pixar 3D animated movie style, soft cinematic lighting, expressive cute stylized characters, highly detailed, warm colors, no text, no watermark"
L = "9 year old Brazilian boy Lucas with curly brown hair, big brown eyes, blue hoodie, jeans, red sneakers"
M = "Brazilian mother Carla in her 30s, long dark straight hair, pink blouse, warm brown skin"
P = "kind female teacher in her 40s with light brown hair in a bun, round glasses, green cardigan"
I = {
 "01-lucas-personagem": (f"{E}, character turnaround sheet of {L}, front view, side view and back view, full body, plain light grey background", "16:9"),
 "02-mae-personagem": (f"{E}, character turnaround sheet of {M}, front view, side view and back view, full body, plain light grey background", "16:9"),
 "03-professora-personagem": (f"{E}, character turnaround sheet of {P}, front view, side view and back view, full body, plain light grey background", "16:9"),
 "04-cena-recreio-lerdo": (f"{E}, school playground, three kids pointing and laughing cruelly at {L} who sits alone on a bench holding back tears, dramatic low angle", "9:16"),
 "05-cena-diretoria": (f"{E}, school office, {P} handing a note to shocked {M}, tense atmosphere", "9:16"),
 "06-cena-noite-decisao": (f"{E}, night kitchen with blue moonlight, {M} wiping a tear and looking determined, phone glowing on the table", "9:16"),
 "07-cena-estudo-timer": (f"{E}, cozy study desk with a colorful visual timer and a checklist, {L} smiling and checking an item while {M} cheers beside him like a coach", "9:16"),
 "08-cena-nota-10": (f"{E}, bright classroom, {L} jumping with joy holding a test with a big red 10, classmates clapping, confetti in the air, {P} smiling", "9:16"),
 "09-cena-final-abraco": (f"{E}, {M} hugging {L} in a cozy living room, both smiling at the camera, golden hour light", "9:16"),
}
for n, (p, ar) in I.items():
    out = Path(n + ".png")
    if out.exists(): continue
    r = subprocess.run(["higgsfield.cmd", "generate", "create", "z_image", "--prompt", p, "--aspect_ratio", ar, "--wait"], capture_output=True, text=True, encoding="utf-8")
    u = re.findall(r"https://\S+\.(?:png|jpg|jpeg|webp)", r.stdout + r.stderr)
    if u: urllib.request.urlretrieve(u[-1], out); print("ok", n, flush=True)
    else: print("FALHOU", n, (r.stdout + r.stderr)[-200:], flush=True)
