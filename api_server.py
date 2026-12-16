"""Backend API for the Cloudflare Worker: POST /tts {text, style} -> audio/wav"""
import io, os, argparse
import soundfile as sf
import uvicorn
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from voxcpm import VoxCPM

p = argparse.ArgumentParser()
p.add_argument("--model", default="openbmb/VoxCPM2")
p.add_argument("--device", default="auto")
p.add_argument("--port", type=int, default=8000)
args = p.parse_args()
TOKEN = os.environ.get("API_TOKEN", "")

model = VoxCPM.from_pretrained(args.model, load_denoiser=False, optimize=False, device=args.device)
SR = model.tts_model.sample_rate
app = FastAPI()


class Req(BaseModel):
    text: str
    style: str = ""


@app.post("/tts")
def tts(r: Req, authorization: str = Header(default="")):
    if TOKEN and authorization != f"Bearer {TOKEN}":
        raise HTTPException(401, "unauthorized")
    text = r.text.strip()[:500]
    if not text:
        raise HTTPException(400, "empty text")
    if r.style.strip():
        text = f"({r.style.strip()[:200]}){text}"
    wav = model.generate(text=text, inference_timesteps=10)
    buf = io.BytesIO()
    sf.write(buf, wav, SR, format="WAV")
    return Response(buf.getvalue(), media_type="audio/wav")


uvicorn.run(app, host="0.0.0.0", port=args.port)
