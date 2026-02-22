from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import json, numpy as np
from pathlib import Path

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

data = json.loads(Path("api/data.json").read_text())

class Body(BaseModel):
    regions: List[str]
    threshold_ms: float

@app.post("/api/latency")
def latency(body: Body):
    result = {}
    for region in body.regions:
        records = [r for r in data if r["region"] == region]
        latencies = [r["latency_ms"] for r in records]
        uptimes = [r["uptime_pct"] for r in records]
        result[region] = {
            "avg_latency": np.mean(latencies),
            "p95_latency": np.percentile(latencies, 95),
            "avg_uptime": np.mean(uptimes),
            "breaches": sum(1 for l in latencies if l > body.threshold_ms)
        }
    return result
