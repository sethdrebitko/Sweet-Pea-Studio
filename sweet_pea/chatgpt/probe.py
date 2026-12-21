"""Check local Codex schemas without launching a server or logging in."""

import json
import os
from pathlib import Path
import subprocess
import tempfile


def variants(path, field):
    schema = json.loads(path.read_text(encoding="utf-8"))
    return {
        value: variant
        for variant in schema["oneOf"]
        for value in variant["properties"][field]["enum"]
    }


def check(root):
    out = root / "schema"
    subprocess.run(
        ["codex", "app-server", "generate-json-schema", "--out", str(out)],
        env={"PATH": os.environ["PATH"], "HOME": str(root), "CODEX_HOME": str(root)},
        cwd=root,
        check=True,
        timeout=30,
    )
    requests = variants(out / "ClientRequest.json", "method")
    required = {"initialize", "account/read", "account/login/start", "account/login/cancel", "account/logout"}
    missing = required.difference(requests)
    if missing:
        raise SystemExit(f"Missing Codex requests: {sorted(missing)}")
    notifications = variants(out / "ServerNotification.json", "method")
    if "account/login/completed" not in notifications:
        raise SystemExit("Missing login completion notification")
    params = variants(out / "v2/LoginAccountParams.json", "type")
    response = variants(out / "v2/LoginAccountResponse.json", "type")
    if "chatgpt" not in params or not {"authUrl", "loginId"}.issubset(response["chatgpt"]["required"]):
        raise SystemExit("Missing ChatGPT browser login fields")


if __name__ == "__main__":
    try:
        with tempfile.TemporaryDirectory() as directory:
            check(Path(directory))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Cannot verify Codex schema: {error}") from error
    print("PASS: Codex advertises ChatGPT browser login, account read, cancellation and logout.")
