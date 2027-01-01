import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path


def sanitize_record(record: dict) -> dict:
    clean = dict(record)
    for secret_key in ("token", "api_key", "rtsp_url", "credentials"):
        clean.pop(secret_key, None)
    return clean


def build_batch(spool_path: Path, out_path: Path) -> dict:
    lines = []
    with spool_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            lines.append(json.dumps(sanitize_record(json.loads(line))))
    payload = ("\n".join(lines) + ("\n" if lines else "")).encode("utf-8")
    out_path.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    return {"records": len(lines), "bytes": len(payload), "sha256": digest}


def upload_gcs(bucket: str, object_name: str, batch_path: Path, bearer_token: str) -> int:
    quoted = urllib.parse.quote(object_name, safe="")
    url = f"https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o?uploadType=media&name={quoted}"
    req = urllib.request.Request(
        url,
        data=batch_path.read_bytes(),
        method="POST",
        headers={
            "Authorization": f"Bearer {bearer_token}",
            "Content-Type": "application/x-ndjson",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spool", required=True)
    parser.add_argument("--out", default="/tmp/winrose_batch.jsonl")
    parser.add_argument("--bucket", default="winrose-telemetry-staging")
    parser.add_argument("--object", default="scada/batch.jsonl")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()

    meta = build_batch(Path(args.spool), Path(args.out))
    if not args.live:
        print(json.dumps({"mode": "dry_run", "out": args.out, **meta}))
        return 0

    token = os.environ.get("GCP_ACCESS_TOKEN", "")
    if not token:
        print("Missing GCP_ACCESS_TOKEN", file=sys.stderr)
        return 2
    status = upload_gcs(args.bucket, args.object, Path(args.out), token)
    print(json.dumps({"mode": "live", "http_status": status, **meta}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
