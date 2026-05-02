"""Structured audit logger for scoring requests."""

import json
import logging
import sys
from datetime import datetime
from typing import List
from uuid import UUID

# ── configure root audit logger ──────────────────────────────────────
_logger = logging.getLogger("audit")
_logger.setLevel(logging.INFO)

_handler = logging.StreamHandler(sys.stdout)
_handler.setFormatter(logging.Formatter("%(message)s"))
_logger.addHandler(_handler)


async def log_score_event(
    request_id: UUID,
    timestamp: datetime,
    land_area_acres: float,
    crop_type: str,
    repayment_history_score: float,
    annual_income_band: str,
    score: float,
    reason_codes: List[str],
) -> None:
    """Emit a single structured JSON log line per scoring request.

    Sensitive fields (if any existed) would be excluded here.
    """
    entry = {
        "event": "score_request",
        "request_id": str(request_id),
        "timestamp": timestamp.isoformat(),
        "input": {
            "land_area_acres": land_area_acres,
            "crop_type": crop_type,
            "repayment_history_score": repayment_history_score,
            "annual_income_band": annual_income_band,
        },
        "output": {
            "score": score,
            "reason_codes": reason_codes,
        },
    }
    _logger.info(json.dumps(entry))
