def slice_relevant_config(config_snippet: str, max_lines: int = 40) -> str:
    """Returns a trimmed config or code snippet to keep agent context grounded."""
    lines = config_snippet.splitlines()
    return "\n".join(lines[:max_lines])
