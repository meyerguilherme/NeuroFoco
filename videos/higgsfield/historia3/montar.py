# Monta os prompts e o PROMPTS.md. Uso: python montar.py
from pathlib import Path
A = Path(__file__).parent
BASE = '''3D animated family film, cute expressive stylized characters, soft cinematic lighting, warm colors, smooth fluid character animation, dynamic camera, vertical 9:16. All dialogue in Brazilian Portuguese with natural lip-sync. Emotional soundtrack and crisp sound effects.

CHARACTERS (keep exactly the same face, hair and clothes in every shot, following the reference images):
- MANU: 8-year-old Brazilian girl, light brown skin, curly brown hair in two puffs with yellow hair ties, turquoise hoodie with a yellow star, pink sneakers. Sweet, small child voice.
- CARLA, her mother: Brazilian woman in her 30s, tan skin, short wavy dark brown bob, coral blouse, jeans. Warm voice. She is also the NARRATOR.

BURNED-IN CAPTIONS: on-screen captions in Brazilian Portuguese during the whole video, synced word by word with the speech. Bold rounded white font, thick black outline, spoken word highlighted in yellow, lower third, maximum 4 words at a time, small pop-in animation. Use EXACTLY the caption texts below, with correct Portuguese accents. Never cover the faces. No other text, no logo, no watermark.
'''
S = [
(0,3,'HOOK. Starts in the middle of the action, no intro. Night kitchen table. Extreme close-up: CARLA rips a page out of a school notebook, paper pieces fly toward the camera in slow motion. Fast pull-out to her exhausted, angry face as she shouts: "Três horas pra fazer UMA conta!" Sound: loud paper rip, then sudden silence.','"Três horas" / "pra fazer UMA conta!" (the word UMA huge, in red, shaking)'),
(3,7,'The paper pieces land slowly on the floor. MANU kneels, picking them up one by one, eyes full of tears. She looks up and whispers: "Desculpa, mãe. Eu tentei." Slow push-in on her face, then a cut to CARLA covering her mouth, realizing what she did. One low, sad piano note.','"Desculpa, mãe." / "Eu tentei."'),
(7,11,'Late at night, kitchen lit by one lamp. CARLA sits alone, crying, carefully taping the torn page back together. Slow dolly around her. Voice-over, broken: "Naquela noite, eu colei o caderno chorando."','"Naquela noite," / "eu colei o caderno" / "chorando."'),
(11,15,'Her phone lights up her face with a warm golden glow. She stops crying, leans in, her eyes widen with hope. Voice-over: "Ela não precisava de grito. Precisava de método." The music starts to rise.','"Ela não precisava" / "de grito." / "Precisava de método."'),
(15,20,'Hard cut to a bright, colorful morning, upbeat music on the beat. Quick shots: MANU turns a big round yellow timer; she writes, focused, with CARLA sitting calmly beside her; both jump and dance over cushions, laughing; MANU runs back to the table. Voice-over, light and happy: "Dez minutos de foco. Pausa pra se mexer. E volta!"','"Dez minutos" / "de foco." / "Pausa pra se mexer." / "E volta!"'),
(20,25,'Another afternoon. CARLA walks into the kitchen and freezes: MANU is already at the table, turning the timer by herself, the taped notebook open in front of her. MANU looks up, proud: "Mãe, hoje eu faço sozinha!" CARLA laughs with happy tears. The music swells.','"Mãe, hoje" / "eu faço sozinha!"'),
(25,30,'CARLA hugs MANU from behind, golden light, both look straight into the camera. CARLA says, warm and direct: "Quer o passo a passo? Comenta FOCO que eu te mando." MANU points down to the comments and winks. Final bright chime. Hold the last frame.','"Quer o" / "passo a passo?" / "Comenta FOCO" / "que eu te mando." (the word FOCO huge, in yellow)'),
]
def p(a,b):
    return BASE + ''.join(f'\n[{i-a}-{f-a}s] {t}\nCaption: {c}\n' for i,f,t,c in S if i>=a and f<=b)
P = {"prompt-30s": p(0,30), "prompt-parte-1": p(0,15), "prompt-parte-2": p(15,30)}
for n,t in P.items(): (A/f"{n}.txt").write_text(t, encoding="utf-8")
(A/"PROMPTS.md").write_text(f'''# "Três horas pra fazer UMA conta" · Reel de 30 s no Picsart (Wan)

**História:** exausta, a mãe rasga o caderno da filha. A Manu pede desculpa: "Eu tentei". De madrugada, a mãe cola o caderno chorando e descobre que faltava método. Com tempo curto, pausa e volta, a Manu passa a fazer o dever sozinha.

## Opção A: Wan 3.0 (um vídeo só)
- 9:16, 30 s, áudio ligado. Cole `prompt-30s.txt`.
- Imagens de referência, por prioridade: 01, 02, 03, 07, 09. Se couberem mais: 05, 06, 08.

## Opção B: Wan 2.7 (dois vídeos de 15 s, juntar no CapCut)
- Parte 1: `prompt-parte-1.txt` com as imagens 01, 02, 03, 05, 06.
- Parte 2: `prompt-parte-2.txt` com as imagens 01, 02, 07, 08, 09.

Se a legenda sair com erro, apague do prompt o bloco BURNED-IN CAPTIONS e as linhas Caption e use a legenda automática do CapCut.

A imagem 04 é opcional: nela a Manu está de short, e nas outras de legging.

## Legenda do post
Eu também já perdi a paciência na hora do dever. 💛
O que mudou aqui não foi gritar mais. Foi ter um passo a passo: tempo curto, pausa e volta.
Comenta FOCO que eu te mando o link.

## Prompt de 30 s
```
{P["prompt-30s"]}```
''', encoding="utf-8")
