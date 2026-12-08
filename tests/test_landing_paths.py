from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_robots_txt_points_at_sitemap() -> None:
    text = (ROOT / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in text
    assert "Sitemap: https://kwizzlesurp.com/sitemap.xml" in text


def test_sitemap_is_xml_not_html() -> None:
    raw = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    assert raw.lstrip().startswith("<?xml")
    assert "<html" not in raw.lower()
    root = ET.fromstring(raw)
    locs = [el.text for el in root.iter() if el.tag.endswith("loc")]
    assert "https://kwizzlesurp.com/" in locs
    assert "https://kwizzlesurp.com/packs/" in locs


def test_favicon_is_binary_icon() -> None:
    data = (ROOT / "favicon.ico").read_bytes()
    assert data[:4] == b"\x00\x00\x01\x00"
    assert b"<!DOCTYPE html>" not in data


def test_status_widget_reads_health_not_schema() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "https://x402-mcp.onrender.com/health" in html
    assert "wallet_configured" in html
    assert "pay_to_configured" in html
    assert "eip155:8453" in html
    assert re.search(r'id="network-status"[^>]*>Checking\.\.\.', html)
    assert "config.EVM_PRIVATE_KEY" not in html


def test_render_routes_keep_mcp_handoffs() -> None:
    yaml = (ROOT / "render.yaml").read_text(encoding="utf-8")
    assert "destination: /index.html" not in yaml
    assert "name: kwizzle-landing-docker" in yaml
    assert "runtime: docker" in yaml
    assert "healthCheckPath: /health" in yaml
    assert "\n    routes:" not in yaml
    proxy = (ROOT / "nginx-x402-proxy.conf").read_text(encoding="utf-8")
    assert "https://x402-mcp.onrender.com/.well-known/mcp" in proxy
    assert "https://x402-mcp.onrender.com;" in proxy


def test_packs_gallery_page_exists() -> None:
    html = (ROOT / "packs" / "index.html").read_text(encoding="utf-8")
    assert "/sample-packs/real-estate-listing-descriptions/pack.pdf" in html
    assert "POST /api/packs" in html


def test_sample_pack_artifacts_committed() -> None:
    sample = ROOT / "sample-packs" / "real-estate-listing-descriptions"
    assert (sample / "input.json").is_file()
    assert (sample / "pack.pdf").read_bytes()[:4] == b"%PDF"
    assert (sample / "manifest.json").is_file()


def test_health_and_manifest_handoff_pages_exist() -> None:
    health = (ROOT / "health" / "index.html").read_text(encoding="utf-8")
    manifest = (ROOT / ".well-known" / "mcp" / "index.html").read_text(encoding="utf-8")
    assert "https://x402-mcp.onrender.com/health" in health
    assert "https://x402-mcp.onrender.com/.well-known/mcp" in manifest


def test_seo_and_protocol_upgrades_present() -> None:
    import json

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "Predictive Crypto Intelligence Hub for AI Agents." in html
    assert re.search(r"<h1[^>]*>.*?Predictive Crypto Intelligence Hub for AI Agents\..*?</h1>", html, re.S)
    for kw in (
        "Predictive Alpha",
        "On-chain Market Intelligence",
        "x402 Monetized API",
        "Autonomous Trading Data",
    ):
        assert kw in html

    for tool in (
        "fetch_price",
        "analyze_volatility",
        "aggregate_sentiment",
        "calculate_risk_score",
        "generate_market_report",
    ):
        assert tool in html

    for link in (
        "/docs",
        "/docs/automate-volatility-alerts.html",
        "/docs/integrate-predictive-alpha.html",
        "/docs/reduce-slippage-sentiment.html",
        "/.well-known/mcp.json",
    ):
        assert link in html

    # Check JSON-LD
    ld_match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert ld_match is not None
    ld_data = json.loads(ld_match.group(1))
    graph_str = json.dumps(ld_data)
    assert '"API Service"' in graph_str
    assert '"Financial Market Analysis"' in graph_str

    # Check .well-known/mcp.json
    mcp_json = json.loads((ROOT / ".well-known" / "mcp.json").read_text(encoding="utf-8"))
    assert "alpha-sentinel" in mcp_json["mcpServers"]
    assert "x402-mcp" in mcp_json["mcpServers"]

    # Check docs files and clean-URL subdirectories
    for doc_path in (
        ROOT / "docs" / "index.html",
        ROOT / "docs" / "automate-volatility-alerts.html",
        ROOT / "docs" / "integrate-predictive-alpha.html",
        ROOT / "docs" / "reduce-slippage-sentiment.html",
        ROOT / "docs" / "automate-volatility-alerts" / "index.html",
        ROOT / "docs" / "integrate-predictive-alpha" / "index.html",
        ROOT / "docs" / "reduce-slippage-sentiment" / "index.html",
    ):
        assert doc_path.exists() and doc_path.stat().st_size > 1000


def test_apexseo_project_card_and_assets_present() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "ApexSEO GEO &amp; AI-Crawler Audit MCP" in html
    assert "https://apexseo-geo-mcp.vercel.app" in html
    assert "https://github.com/kwizzlesurp10-ctrl/apexseo-geo-mcp" in html
    assert "/assets/img/apexseo-geo-mcp.png" in html
    assert "/assets/img/apexseo-geo-mcp.webp" in html
    png_bytes = (ROOT / "assets" / "img" / "apexseo-geo-mcp.png").read_bytes()
    webp_bytes = (ROOT / "assets" / "img" / "apexseo-geo-mcp.webp").read_bytes()
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    assert webp_bytes[:4] == b"RIFF" and webp_bytes[8:12] == b"WEBP"


def test_x402_mcp_banner_and_card_assets_present() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "/assets/img/x402-mcp-banner.webp" in html
    assert "/assets/img/x402-mcp-banner.jpg" in html
    assert "/assets/img/x402-mcp.webp" in html
    assert "/assets/img/x402-mcp.png" in html
    banner_jpg = (ROOT / "assets" / "img" / "x402-mcp-banner.jpg").read_bytes()
    banner_webp = (ROOT / "assets" / "img" / "x402-mcp-banner.webp").read_bytes()
    card_png = (ROOT / "assets" / "img" / "x402-mcp.png").read_bytes()
    card_webp = (ROOT / "assets" / "img" / "x402-mcp.webp").read_bytes()
    assert banner_jpg[:2] == b"\xff\xd8"
    assert banner_webp[:4] == b"RIFF" and banner_webp[8:12] == b"WEBP"
    assert card_png[:8] == b"\x89PNG\r\n\x1a\n"
    assert card_webp[:4] == b"RIFF" and card_webp[8:12] == b"WEBP"

