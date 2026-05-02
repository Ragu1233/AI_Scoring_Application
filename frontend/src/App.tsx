import { useState, FormEvent } from "react";
import {
  fetchScore,
  ApiError,
  type ScoreRequestPayload,
  type ScoreResponsePayload,
} from "./api";
import { getLogs, type LogEntry } from "./logger";

const INCOME_BANDS = ["<2L", "2\u20135L", "5\u201310L", ">10L"] as const;

export default function App() {
  // ── form state ──────────────────────────────────────────────────
  const [landArea, setLandArea] = useState("");
  const [cropType, setCropType] = useState("");
  const [repayment, setRepayment] = useState("");
  const [incomeBand, setIncomeBand] = useState<string>(INCOME_BANDS[0]);

  // ── async state ─────────────────────────────────────────────────
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScoreResponsePayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);

    const payload: ScoreRequestPayload = {
      land_area_acres: parseFloat(landArea),
      crop_type: cropType.trim(),
      repayment_history_score: parseFloat(repayment),
      annual_income_band: incomeBand,
    };

    // Basic client-side guard
    if (isNaN(payload.land_area_acres) || isNaN(payload.repayment_history_score)) {
      setError("Land area and repayment score must be valid numbers.");
      setLoading(false);
      return;
    }

    try {
      const data = await fetchScore(payload);
      setResult(data);
    } catch (err) {
      if (err instanceof ApiError) {
        const detail = (err.body as { detail?: unknown })?.detail;
        setError(typeof detail === "string" ? detail : JSON.stringify(detail));
      } else {
        setError("Network error — is the backend running?");
      }
    } finally {
      setLoading(false);
      setLogs(getLogs());
    }
  };

  return (
    <div className="container">
      <h1>Arbix Scoring</h1>

      <form onSubmit={handleSubmit} className="form">
        <label>
          Land Area (acres)
          <input
            type="number"
            step="any"
            value={landArea}
            onChange={(e) => setLandArea(e.target.value)}
            required
            min="0.01"
          />
        </label>

        <label>
          Crop Type
          <input
            type="text"
            value={cropType}
            onChange={(e) => setCropType(e.target.value)}
            required
          />
        </label>

        <label>
          Repayment History Score (0–100)
          <input
            type="number"
            step="any"
            value={repayment}
            onChange={(e) => setRepayment(e.target.value)}
            required
            min="0"
            max="100"
          />
        </label>

        <label>
          Annual Income Band
          <select value={incomeBand} onChange={(e) => setIncomeBand(e.target.value)}>
            {INCOME_BANDS.map((b) => (
              <option key={b} value={b}>{b}</option>
            ))}
          </select>
        </label>

        <button type="submit" disabled={loading}>
          {loading ? "Scoring…" : "Get Score"}
        </button>
      </form>

      {/* ── Error ──────────────────────────────────────────────── */}
      {error && <div className="error">{error}</div>}

      {/* ── Result ─────────────────────────────────────────────── */}
      {result && (
        <div className="result">
          <h2>Score: {result.score}</h2>
          <p><strong>Request ID:</strong> {result.request_id}</p>
          <p><strong>Reason Codes:</strong></p>
          <ul>
            {result.reason_codes.map((rc, i) => (
              <li key={i}>{rc}</li>
            ))}
          </ul>
          <p className="ts">Timestamp: {result.timestamp}</p>
        </div>
      )}

      {/* ── Log panel ──────────────────────────────────────────── */}
      {logs.length > 0 && (
        <details className="log-panel">
          <summary>Request / Response Log ({logs.length} entries)</summary>
          <pre>{JSON.stringify(logs, null, 2)}</pre>
        </details>
      )}
    </div>
  );
}
