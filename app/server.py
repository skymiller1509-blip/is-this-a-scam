"""FastAPI app for Is This a Scam? (stateless, runs on Vercel)."""
import json, pathlib
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app.graph import check

ROOT = pathlib.Path(__file__).resolve().parent
SAMPLES = json.loads((ROOT.parent / "data" / "samples.json").read_text())
app = FastAPI(title="Is This a Scam?")


class CheckRequest(BaseModel):
    message: str


@app.get("/api/samples")
def samples():
    return SAMPLES


@app.post("/api/check")
def check_message(req: CheckRequest):
    if not req.message.strip():
        raise HTTPException(400, "Paste a message to check.")
    s = check(req.message)
    return {"verdict": s["verdict"], "links": s["links"], "patterns": s["patterns"], "verify": s["verify"], "log": s["log"]}


@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "web" / "index.html").read_text()
