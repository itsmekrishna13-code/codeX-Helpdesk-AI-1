export type ApiErrorCode = "network" | "timeout" | "rate_limit" | "server" | "unauthorized" | "not_found" | "aborted";

export class ApiError extends Error {
  code: ApiErrorCode;
  status: number;
  constructor(code: ApiErrorCode, status = 0) {
    super(code);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

export const isAborted = (e: unknown) => e instanceof ApiError && e.code === "aborted";

export function codeFromStatus(status: number): ApiErrorCode {
  if (status === 401 || status === 403) return "unauthorized";
  if (status === 404) return "not_found";
  if (status === 429) return "rate_limit";
  return "server";
}

export function toApiError(e: unknown): ApiError {
  if (e instanceof ApiError) return e;
  if (e instanceof DOMException && e.name === "AbortError") return new ApiError("aborted");
  return new ApiError("network");
}
