# Uso: python gerar.py [prefixos]. Só gera o que ainda não existe.
import subprocess, re, sys, urllib.request
from pathlib import Path
A = Path(__file__).parent
E = "3D animated family feature film style, soft cinematic lighting, expressive cute stylized characters with big eyes, highly detailed, warm colors, no text, no watermark"
K = "Manu, an 8 year old Brazilian girl with light brown skin, curly brown hair in two puffs with yellow hair ties, turquoise hoodie with a yellow star on the chest, grey leggings, pink sneakers"
M = "Carla, a Brazilian mother in her 30s with tan skin, short wavy dark brown bob hair, coral blouse, jeans"
F = "character turnaround sheet, the same single character shown three times: front view, side view and back view, full body, plain light grey background, "
I = {
 "02-carla-mae-personagem": (F + M, "16:9"),
 "03-cena-rasga-caderno": (f"Night kitchen table, dramatic close low angle: {M}, exhausted and angry, ripping a page out of a school notebook, torn paper pieces flying toward the camera. Behind her, {K}, startled", "9:16"),
 "04-cena-eu-tentei": (f"Kitchen floor at night, {K}, kneeling, picking up torn pieces of notebook paper, looking up with eyes full of tears, sad, soft blue light", "9:16"),
 "05-cena-cola-caderno": (f"Late night, dark kitchen lit by one lamp, {M}, alone at the table, tears on her cheeks, carefully repairing a torn notebook page with clear tape", "9:16"),
 "06-cena-descobre-metodo": (f"Cozy kitchen in the evening, warm lamp light, {M}, sitting at the table, smiling with hope while looking at her phone, warm golden light on her face, an open notebook on the table", "9:16"),
 "07-cena-timer": (f"Bright morning kitchen, {K}, sitting at the table, smiling, turning a big round yellow countdown timer next to an open notebook, {M}, sitting calmly beside her, smiling. No letters anywhere", "9:16"),
 "08-cena-pausa": (f"Sunny living room, {K}, jumping over cushions with open arms, laughing, {M}, dancing beside her, dynamic joyful motion", "9:16"),
 "09-cena-faz-sozinha": (f"Sunny afternoon kitchen. In the foreground {K}, sitting at the table, proud big smile, pencil in hand, a notebook and a round yellow timer in front of her. In the background at the doorway, {M}, surprised, hand on her chest, happy tears", "9:16"),
 "01-manu-e-carla-final": (f"Bright kitchen, golden hour. On the left {M}, wearing only a plain short sleeve coral blouse and jeans. On the right, standing on a chair beside her, {K}. They hug side by side, smiling warmly, looking straight at the camera, empty space at the top", "9:16"),
}
for n, (p, ar) in I.items():
    out = A / (n + ".png")
    if out.exists() or (len(sys.argv) > 1 and n[:2] not in sys.argv[1:]): continue
    r = subprocess.run(["higgsfield.cmd", "generate", "create", "z_image", "--prompt", f"{E}. {p}", "--aspect_ratio", ar, "--wait"], capture_output=True, text=True, encoding="utf-8")
    u = re.findall(r"https://\S+\.(?:png|jpg|jpeg|webp)", r.stdout + r.stderr)
    if u: urllib.request.urlretrieve(u[-1], out); print("ok", n, flush=True)
    else: print("FALHOU", n, (r.stdout + r.stderr)[-200:], flush=True)
