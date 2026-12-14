"""Gera imagem via Hugging Face Space (Qwen-Image-Fast). Uso: python gerar_imagem.py saida.png "prompt" [9:16] [seed]"""
import sys, shutil, pathlib
from gradio_client import Client
from huggingface_hub import get_token
out, prompt = sys.argv[1], sys.argv[2]
ar = sys.argv[3] if len(sys.argv) > 3 else "1:1"
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 7
c = Client("mcp-tools/Qwen-Image-Fast", token=get_token())
r = c.predict(prompt=prompt, seed=seed, randomize_seed=False, aspect_ratio=ar, guidance_scale=1, num_inference_steps=8, api_name="/generate_image")
src = r[0] if isinstance(r, (list, tuple)) else r
src = src.get("path", src) if isinstance(src, dict) else src
pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
shutil.copy(src, out); print("ok", out)
