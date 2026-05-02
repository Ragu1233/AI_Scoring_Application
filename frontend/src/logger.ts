/**
 * Simple client-side logger.
 * Logs to console AND accumulates entries so the UI can display them.
 */

export interface LogEntry {
  timestamp: string;
  direction: "REQUEST" | "RESPONSE" | "ERROR";
  data: unknown;
}

const _logs: LogEntry[] = [];

function _now(): string {
  return new Date().toISOString();
}

export function logRequest(payload: unknown): void {
  const entry: LogEntry = { timestamp: _now(), direction: "REQUEST", data: payload };
  _logs.push(entry);
  console.log(`[${entry.timestamp}] REQUEST →`, payload);
}

export function logResponse(data: unknown): void {
  const entry: LogEntry = { timestamp: _now(), direction: "RESPONSE", data };
  _logs.push(entry);
  console.log(`[${entry.timestamp}] RESPONSE ←`, data);
}

export function logError(error: unknown): void {
  const entry: LogEntry = { timestamp: _now(), direction: "ERROR", data: error };
  _logs.push(entry);
  console.error(`[${entry.timestamp}] ERROR ✕`, error);
}

/** Return a shallow copy of all accumulated log entries. */
export function getLogs(): LogEntry[] {
  return [..._logs];
}
