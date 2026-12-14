import sys, shutil
from gradio_client import Client, handle_file
from huggingface_hub import get_token
img, saida, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
dur = float(sys.argv[4]) if len(sys.argv) > 4 else 5
c = Client("zerogpu-aoti/wan2-2-fp8da-aoti-faster", token=get_token(), verbose=False)
v, seed = c.predict(handle_file(img), prompt, 6, "static, blurry, deformed, extra fingers, text, subtitles", dur, 1, 1, 42, True, api_name="/generate_video")
shutil.copy(v["video"] if isinstance(v, dict) else v, saida)
print("ok", saida)
