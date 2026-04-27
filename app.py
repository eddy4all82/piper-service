from pathlib import Path
import subprocess
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

MODELS_DIR = Path("/models")
OUTPUT_DIR = Path("/tmp/piper-output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/speak")
def speak():
    model = MODELS_DIR / "voice.onnx"

    if not model.exists():
        raise HTTPException(status_code=500, detail="Model file /models/voice.onnx not found")

    output_file = OUTPUT_DIR / f"{uuid.uuid4()}.wav"
    text = "Hello from Piper on Railway"

    cmd = [
        "python",
        "-m",
        "piper",
        "--model",
        str(model),
        "--output_file",
        str(output_file),
    ]

    try:
        subprocess.run(cmd, input=text.encode("utf-8"), check=True)
    except subprocess.CalledProcessError as exc:
        raise HTTPException(status_code=500, detail=f"Piper failed: {exc}") from exc

    return FileResponse(output_file, media_type="audio/wav", filename="speech.wav")
