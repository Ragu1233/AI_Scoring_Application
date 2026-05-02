"""FastAPI application — single POST /score endpoint."""

import uuid
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.logger import log_score_event
from app.models import ScoreRequest, ScoreResponse
from app.scoring import compute_score

app = FastAPI(title="Arbix Scoring Service", version="0.1.0")

# Allow the React dev server to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/score", response_model=ScoreResponse)
async def score(payload: ScoreRequest) -> ScoreResponse:
    """Accept a scoring request, compute the score, log it, and return."""
    request_id = uuid.uuid4()
    timestamp = datetime.now(timezone.utc)

    score_value, reason_codes = await compute_score(payload)

    # Audit log (async, but non-blocking for this simple impl)
    await log_score_event(
        request_id=request_id,
        timestamp=timestamp,
        land_area_acres=payload.land_area_acres,
        crop_type=payload.crop_type,
        repayment_history_score=payload.repayment_history_score,
        annual_income_band=payload.annual_income_band.value,
        score=score_value,
        reason_codes=reason_codes,
    )

    return ScoreResponse(
        request_id=request_id,
        score=score_value,
        reason_codes=reason_codes,
        timestamp=timestamp,
    )
