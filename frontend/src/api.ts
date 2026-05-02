import { logRequest, logResponse, logError } from "./logger";

export interface ScoreRequestPayload {
  land_area_acres: number;
  crop_type: string;
  repayment_history_score: number;
  annual_income_band: string;
}

export interface ScoreResponsePayload {
  request_id: string;
  score: number;
  reason_codes: string[];
  timestamp: string;
}

const API_URL = "/score";

export async function fetchScore(
  payload: ScoreRequestPayload
): Promise<ScoreResponsePayload> {
  logRequest(payload);

  const res = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    let errorBody: unknown;
    try {
      errorBody = await res.json();
    } catch {
      errorBody = { detail: res.statusText };
    }
    logError(errorBody);
    throw new ApiError(res.status, errorBody);
  }

  const data: ScoreResponsePayload = await res.json();
  logResponse(data);
  return data;
}

export class ApiError extends Error {
  status: number;
  body: unknown;

  constructor(status: number, body: unknown) {
    super(`API error ${status}`);
    this.status = status;
    this.body = body;
  }
}
