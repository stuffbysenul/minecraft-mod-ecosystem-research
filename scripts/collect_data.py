"""Collect public Minecraft mod metadata with caching, retries, and provenance.

The collector is intentionally conservative: API-specific fields are preserved where
possible and missing values are not converted to zero. It can run Modrinth without a
key; CurseForge is skipped unless CURSEFORGE_API_KEY is present.
"""
from __future__ import annotations
import argparse, hashlib, json, os, random, time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import requests

TARGET_VERSIONS = ["1.16.5", "1.18.2", "1.19.2", "1.20.1"]
TARGET_LOADERS = ["forge", "fabric", "neoforge", "quilt"]

@dataclass
class Client:
    user_agent: str
    timeout: float = 30.0
    retries: int = 5
    session: requests.Session = requests.Session()

    def get_json(self, url: str, params: dict[str, Any] | None = None, headers: dict[str, str] | None = None) -> tuple[Any, dict[str, Any]]:
        hdr = {"User-Agent": self.user_agent, "Accept": "application/json"}
        hdr.update(headers or {})
        last = None
        for attempt in range(self.retries + 1):
            try:
                response = self.session.get(url, params=params, headers=hdr, timeout=self.timeout)
                if response.status_code == 429 or response.status_code >= 500:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.replace('.', '', 1).isdigit() else min(60, 2 ** attempt) + random.random()
                    time.sleep(delay)
                    last = f"HTTP {response.status_code}"
                    continue
                response.raise_for_status()
                return response.json(), {"status": response.status_code, "headers": dict(response.headers), "url": response.url, "attempt": attempt}
            except (requests.RequestException, ValueError) as exc:
                last = repr(exc)
                if attempt < self.retries:
                    time.sleep(min(60, 2 ** attempt) + random.random())
        raise RuntimeError(f"request failed after retries: {url}: {last}")

def write_json(path: Path, payload: Any) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()

def collect_modrinth(client: Client, raw: Path, limit: int = 100) -> list[dict[str, Any]]:
    rows, offset = [], 0
    while True:
        params = {"facets": json.dumps([["project_type:mod"], [f"categories:{x}" for x in TARGET_LOADERS]], separators=(",", ":")), "limit": limit, "offset": offset}
        data, meta = client.get_json("https://api.modrinth.com/v2/search", params)
        write_json(raw / "modrinth" / f"search_{offset}.json", {"data": data, "meta": meta, "params": params})
        hits = data.get("hits", [])
        rows.extend({"source": "modrinth", "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), **hit} for hit in hits)
        if len(hits) < limit: break
        offset += limit
    return rows

def collect_curseforge(client: Client, raw: Path, limit: int = 50) -> list[dict[str, Any]]:
    key = os.getenv("CURSEFORGE_API_KEY")
    if not key: return []
    rows, index = [], 0
    headers = {"x-api-key": key}
    while True:
        params = {"gameId": 432, "classId": 6, "pageSize": limit, "index": index, "sortField": 2, "sortOrder": "desc"}
        data, meta = client.get_json("https://api.curseforge.com/v1/mods/search", params, headers)
        write_json(raw / "curseforge" / f"search_{index}.json", {"data": data, "meta": {k: v for k, v in meta.items() if k != "headers"}, "params": params})
        hits = data.get("data", [])
        rows.extend({"source": "curseforge", "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), **hit} for hit in hits)
        if len(hits) < limit: break
        index += limit
    return rows

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data"))
    ap.add_argument("--user-agent", required=True)
    ap.add_argument("--max-projects", type=int, default=0)
    args = ap.parse_args()
    client = Client(args.user_agent)
    modrinth = collect_modrinth(client, args.out / "raw")
    curseforge = collect_curseforge(client, args.out / "raw")
    rows = modrinth + curseforge
    if args.max_projects: rows = rows[:args.max_projects]
    normalized = args.out / "normalized"; normalized.mkdir(parents=True, exist_ok=True)
    (normalized / "projects.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
    manifest = {"retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "user_agent": args.user_agent, "target_versions": TARGET_VERSIONS, "target_loaders": TARGET_LOADERS, "counts": {"modrinth": len(modrinth), "curseforge": len(curseforge), "combined_rows": len(rows)}, "curseforge_key_present": bool(os.getenv("CURSEFORGE_API_KEY")), "synthetic": False}
    write_json(args.out / "collection_manifest.json", manifest)
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__": main()
