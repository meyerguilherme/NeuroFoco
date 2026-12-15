# Uso: python gerar.py [prefixos]. Ex.: python gerar.py 01 02. Só gera o que ainda não existe.
import subprocess, re, sys, urllib.request
from pathlib import Path
A = Path(__file__).parent
E = "3D animated family feature film style, soft cinematic lighting, expressive cute stylized characters with big eyes, highly detailed, warm colors, no text, no watermark"
C = "Caio, a 10 year old Black Brazilian boy with dark brown skin, short fluffy black afro hair, round yellow glasses, green and white striped t-shirt, beige shorts, white sneakers"
M = "Renata, a Black Brazilian mother in her 30s with dark brown skin, long black box braids tied back with an orange headband, mustard yellow cardigan over a white t-shirt, jeans"
T = "Aunt Sonia, a plump light-skinned woman in her 60s with short curly bright red hair, purple leopard print blouse, big gold hoop earrings, red lipstick"
AM = "a blonde girl with pigtails and a red overall, and an Asian Brazilian boy with a blue cap"
F = "character turnaround sheet, the same single character shown three times: front view, side view and back view, full body, plain light grey background, "
I = {
 "01-caio-personagem": (F + C, "16:9"),
 "02-renata-mae-personagem": (F + M, "16:9"),
 "03-tia-sonia-personagem": (F + T, "16:9"),
 "04-cena-almoco-tia-acusa": (f"Sunday family lunch table in a Brazilian home with rice, beans and roast chicken. In the foreground {T}, angrily pointing her finger across the table, mouth open scolding. Sitting across from her, {C}, shrinking in his chair, scared and ashamed, a spilled glass of orange juice in front of him. Dramatic low angle", "9:16"),
 "05-cena-mae-em-choque": (f"Close-up at a family lunch table: {M}, frozen in shock, eyes filling with tears, holding a napkin, hugging the shoulder of {C}, who looks down at his plate. Blurred relatives whispering in the background", "9:16"),
 "06-cena-prova-nota-2": (f"Dim bedroom in the late afternoon, {C}, sitting on the floor leaning on the bed, crying quietly, holding a crumpled school test paper with a big red number 2 on it, notebooks scattered around", "9:16"),
 "07-cena-janela-sozinho": (f"View from inside a bedroom: {C}, seen from the side, sad, his hand on the window glass, watching a group of kids happily playing soccer outside on a sunny street, he is alone in blue shadow", "9:16"),
 "08-cena-mae-descobre-metodo": (f"Night living room lit by a lamp, {M}, sitting on the couch with a blanket, looking at her glowing smartphone with hopeful wide eyes and a hand on her chest, a warm golden light from the phone on her face", "9:16"),
 "09-cena-rotina-timer": (f"Bright morning kitchen. {C}, sitting on a chair at the kitchen table, smiling, his hand on a big round red countdown timer standing on the table next to an open notebook. {M}, sitting on the chair beside him at eye level, smiling and encouraging. On the wall behind them, four simple square picture cards with drawings only: a book, a clock, a jumping child, a star. Absolutely no letters or words anywhere", "9:16"),
 "10-cena-pausa-movimento": (f"Sunny living room, {C}, jumping high over cushions on the floor, arms open and laughing, {M}, clapping and dancing beside him, dynamic motion, joyful", "9:16"),
 "11-cena-entendeu": (f"Study desk close-up, {C}, with a huge amazed smile and sparkling eyes, pencil raised, he has just solved a math exercise, colorful blocks and cards on the desk, warm glowing light", "9:16"),
 "12-cena-nota-10": (f"Bright classroom, {C}, jumping with joy, proudly holding up a school test paper with a big red number 10 on it, classmates clapping around him, confetti in the air", "9:16"),
 "13-cena-amigos-rua": (f"Sunny street with colorful Brazilian houses, {C}, running and laughing with a soccer ball together with his friends, {AM}, golden hour, dynamic low angle", "9:16"),
 "14-cena-lendo-por-vontade": (f"Cozy blanket tent in a bedroom with string lights, {C}, lying on his stomach, fascinated, reading a big illustrated book about space, small planets and rockets floating magically out of the pages", "9:16"),
 "15-cena-tia-arrependida": (f"Same Sunday family lunch table, {T}, with her mouth open in surprise and her hand on her chest, looking amazed at {C}, who smiles proudly sitting upright, {M}, smiling calmly behind him with her hands on his shoulders", "9:16"),
 "16-cena-final-chamada": (f"{M}, hugging {C}, from behind, both smiling warmly and looking straight at the camera, he gives a thumbs up, bright home dining room, golden hour, empty space at the top", "9:16"),
}
for n, (p, ar) in I.items():
    out = A / (n + ".png")
    if out.exists() or (len(sys.argv) > 1 and n[:2] not in sys.argv[1:]): continue
    r = subprocess.run(["higgsfield.cmd", "generate", "create", "z_image", "--prompt", f"{E}. {p}", "--aspect_ratio", ar, "--wait"], capture_output=True, text=True, encoding="utf-8")
    u = re.findall(r"https://\S+\.(?:png|jpg|jpeg|webp)", r.stdout + r.stderr)
    if u: urllib.request.urlretrieve(u[-1], out); print("ok", n, flush=True)
    else: print("FALHOU", n, (r.stdout + r.stderr)[-200:], flush=True)
