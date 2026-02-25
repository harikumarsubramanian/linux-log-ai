import re
from datetime import datetime

def classify_log(message):
    msg = message.lower()
    if "error" in msg or "failed" in msg:
        return "ERROR"
    elif "warning" in msg:
        return "WARNING"
    else:
        return "INFO"

def parse_log_line(line):
    pattern = r"^(\w+\s+\d+\s[\d:]+)\s(\S+)\s(.*)$"
    match = re.match(pattern, line)

    if not match:
        return None

    timestamp_str, host, message = match.groups()
    level = classify_log(message)

    return {
        "timestamp": timestamp_str,
        "host": host,
        "level": level,
        "message": message.strip()
    }
def parse_log_file(filepath):
    logs = []
    filename = filepath.split("/")[-1]

    with open(filepath, "r") as f:
        for line in f:
            parsed = parse_log_line(line.strip())
            if parsed:
                parsed["source_file"] = filename
                logs.append(parsed)
    return logs
