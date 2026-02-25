import re
import subprocess
from datetime import datetime


# ==========================================================
# 1️⃣ Extract Login Attempts from TEXT logs (auth.log etc.)
# ==========================================================

def extract_login_sessions(logs):
    """
    Extract login sessions from parsed text logs.
    Works for secure.log / auth.log style logs.
    """

    sessions = []

    login_pattern = re.compile(r"Accepted (password|publickey) for (\w+) from ([\d\.]+)")
    fail_pattern = re.compile(r"Failed password for (invalid user )?(\w+) from ([\d\.]+)")

    for log in logs:
        message = log.get("message", "")
        timestamp = log.get("timestamp", "")

        # Successful login
        login_match = login_pattern.search(message)
        if login_match:
            sessions.append({
                "type": "SUCCESS",
                "user": login_match.group(2),
                "ip": login_match.group(3),
                "timestamp": timestamp
            })

        # Failed login
        fail_match = fail_pattern.search(message)
        if fail_match:
            sessions.append({
                "type": "FAILED",
                "user": fail_match.group(2),
                "ip": fail_match.group(3),
                "timestamp": timestamp
            })

    return sessions


# ==========================================================
# 2️⃣ Parse REAL wtmp file (Binary login history)
# ==========================================================

def parse_wtmp(wtmp_path):
    """
    Parse binary wtmp file using Linux 'last' command.
    Returns structured login session history.
    """

    sessions = []

    try:
        result = subprocess.run(
            ["last", "-f", wtmp_path],
            capture_output=True,
            text=True
        )

        lines = result.stdout.split("\n")

        for line in lines:
            if "wtmp begins" in line or line.strip() == "":
                continue

            parts = line.split()

            if len(parts) < 5:
                continue

            user = parts[0]
            terminal = parts[1]
            ip = parts[2] if re.match(r"\d+\.\d+\.\d+\.\d+", parts[2]) else "local"
            login_time = " ".join(parts[3:8])

            sessions.append({
                "user": user,
                "terminal": terminal,
                "ip": ip,
                "login_time": login_time,
                "raw_line": line
            })

    except Exception as e:
        sessions.append({"error": str(e)})

    return sessions
