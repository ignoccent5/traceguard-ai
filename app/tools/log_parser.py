import re


def extract_error_signals(raw_logs: str) -> dict[str, list[str]]:
    """Extracts HTTP 4xx/5xx status codes, exception tokens, and error lines."""
    lines = [line.strip() for line in raw_logs.splitlines() if line.strip()]
    error_lines = [
        line
        for line in lines
        if any(token in line.lower() for token in ("error", "exception", "timeout", "failed", "fatal"))
    ]
    status_codes = sorted(set(re.findall(r"\b[45]\d{2}\b", raw_logs)))
    return {
        "error_lines": error_lines[:10],
        "status_codes": status_codes,
    }
