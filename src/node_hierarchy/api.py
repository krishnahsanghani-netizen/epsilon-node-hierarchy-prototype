from __future__ import annotations

from typing import Any

from .ingest import IngestError, ingest
from .pipeline import run_pipeline

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel, Field
except Exception as exc:  # pragma: no cover
    raise RuntimeError(
        "FastAPI support requires optional dependencies. Install with: pip install -e .[api]"
    ) from exc


class AnalyzeRequest(BaseModel):
    title: str = Field(default="Concept Graph Prototype")
    text: str | None = Field(default=None, description="Raw content to analyze")
    source: str | None = Field(default=None, description="Path or URL to ingest")
    source_type: str = Field(default="text", description="text|pdf|youtube")


class AnalyzeResponse(BaseModel):
    title: str
    metrics: dict[str, Any]
    hierarchy: dict[str, Any]
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]


app = FastAPI(
    title="Node Hierarchy Prototype API",
    description="Deterministic concept graph and hierarchy service",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    if payload.text and payload.text.strip():
        text = payload.text.strip()
    elif payload.source:
        try:
            text = ingest(payload.source, payload.source_type)
        except IngestError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    else:
        raise HTTPException(status_code=400, detail="Provide either `text` or `source`.")

    result = run_pipeline(text=text, title=payload.title)
    return AnalyzeResponse(
        title=result.title,
        metrics=result.metrics,
        hierarchy=result.hierarchy,
        nodes=[n.__dict__ for n in result.nodes],
        edges=[e.__dict__ for e in result.edges],
    )
