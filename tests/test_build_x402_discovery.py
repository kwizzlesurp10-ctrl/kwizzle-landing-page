from __future__ import annotations

import json
from pathlib import Path

from scripts import build_x402_discovery


def _sample_fetch(service_id: str, ok: bool) -> build_x402_discovery.UpstreamFetch:
    if not ok:
        return build_x402_discovery.UpstreamFetch(
            service_id=service_id,
            url=f"https://{service_id}.example/.well-known/x402",
            document=None,
            error="timeout",
        )
    return build_x402_discovery.UpstreamFetch(
        service_id=service_id,
        url=f"https://{service_id}.example/.well-known/x402",
        document={
            "service": service_id,
            "base_url": f"https://{service_id}.example",
            "resource_details": [
                {
                    "name": f"{service_id}-paid",
                    "url": f"https://{service_id}.example/paid",
                    "method": "GET",
                    "network": "eip155:8453",
                    "price": "$0.01",
                }
            ],
        },
        error=None,
    )


def test_partial_upstream_failure_preserves_existing_files(tmp_path: Path, monkeypatch) -> None:
    out_path = tmp_path / ".well-known" / "x402"
    out_json_path = tmp_path / ".well-known" / "x402.json"
    out_path.parent.mkdir(parents=True)
    sentinel = json.dumps({"service": "sentinel", "catalog": [{"url": "https://sentinel.example"}]}) + "\n"
    out_path.write_text(sentinel, encoding="utf-8")
    out_json_path.write_text(sentinel, encoding="utf-8")

    monkeypatch.setattr(build_x402_discovery, "OUT_PATH", out_path)
    monkeypatch.setattr(build_x402_discovery, "OUT_JSON_PATH", out_json_path)
    monkeypatch.setattr(
        build_x402_discovery,
        "fetch_upstream",
        lambda: [
            _sample_fetch("x402-mcp", True),
            _sample_fetch("alpha-sentinel", True),
            _sample_fetch("x402orcle", False),
            _sample_fetch("x402-crediting-swarm", True),
        ],
    )

    rc = build_x402_discovery.main([])
    assert rc == 1
    assert out_path.read_text(encoding="utf-8") == sentinel
    assert out_json_path.read_text(encoding="utf-8") == sentinel


def test_allow_partial_writes_when_explicitly_requested(tmp_path: Path, monkeypatch) -> None:
    out_path = tmp_path / ".well-known" / "x402"
    out_json_path = tmp_path / ".well-known" / "x402.json"
    out_path.parent.mkdir(parents=True)
    sentinel = json.dumps({"service": "sentinel"}) + "\n"
    out_path.write_text(sentinel, encoding="utf-8")
    out_json_path.write_text(sentinel, encoding="utf-8")

    monkeypatch.setattr(build_x402_discovery, "OUT_PATH", out_path)
    monkeypatch.setattr(build_x402_discovery, "OUT_JSON_PATH", out_json_path)
    monkeypatch.setattr(
        build_x402_discovery,
        "fetch_upstream",
        lambda: [
            _sample_fetch("x402-mcp", True),
            _sample_fetch("alpha-sentinel", False),
            _sample_fetch("x402orcle", True),
            _sample_fetch("x402-crediting-swarm", True),
        ],
    )

    rc = build_x402_discovery.main(["--allow-partial"])
    assert rc == 0
    written = json.loads(out_path.read_text(encoding="utf-8"))
    assert len(written["catalog"]) == 3
    assert out_json_path.read_text(encoding="utf-8") == out_path.read_text(encoding="utf-8")


def test_all_upstream_failure_even_with_allow_partial_preserves_existing(tmp_path: Path, monkeypatch) -> None:
    out_path = tmp_path / ".well-known" / "x402"
    out_json_path = tmp_path / ".well-known" / "x402.json"
    out_path.parent.mkdir(parents=True)
    sentinel = json.dumps({"service": "sentinel"}) + "\n"
    out_path.write_text(sentinel, encoding="utf-8")
    out_json_path.write_text(sentinel, encoding="utf-8")

    monkeypatch.setattr(build_x402_discovery, "OUT_PATH", out_path)
    monkeypatch.setattr(build_x402_discovery, "OUT_JSON_PATH", out_json_path)
    monkeypatch.setattr(
        build_x402_discovery,
        "fetch_upstream",
        lambda: [_sample_fetch(s, False) for s, _ in build_x402_discovery.UPSTREAM_WELL_KNOWN],
    )

    rc = build_x402_discovery.main(["--allow-partial"])
    assert rc == 1
    assert out_path.read_text(encoding="utf-8") == sentinel
    assert out_json_path.read_text(encoding="utf-8") == sentinel
