#!/usr/bin/env python3
"""Minimal stdlib CLI for Gemini Nano Banana 3 transparent cutouts and spatial scenes.

Only exposes the two modes permitted by chart-style:
  - transparent: text-free RGBA cutout (background="transparent") for cutaways & assemblies
  - generate:    map or natural-science scene (never for data charts or flow diagrams)
"""
from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"
MODEL = "gemini-nano-banana-3"
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
VALID_RATIOS = {
    "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4",
    "9:16", "16:9", "21:9", "1:4", "4:1", "1:8", "8:1",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate transparent RGBA cutouts or spatial scenes via gemini-nano-banana-3."
    )
    parser.add_argument(
        "mode",
        choices=["transparent", "generate"],
        help="'transparent' for text-free RGBA cutouts; 'generate' for maps/natural scenes.",
    )
    parser.add_argument("--prompt", required=True, help="Visual prompt (keep cutouts text-free).")
    parser.add_argument("--out", type=Path, required=True, help="Output PNG path.")
    parser.add_argument("--ratio", default="3:2", help="Aspect ratio (default: 3:2).")
    parser.add_argument("--size", default="2K", choices=["1K", "2K", "4K"], help="Image size tier.")
    parser.add_argument(
        "--thinking",
        default="high",
        choices=["minimal", "medium", "high"],
        help="Model thinking level (default: high).",
    )
    parser.add_argument(
        "--previous-id",
        default="",
        help="Optional previous_interaction_id for targeted follow-up adjustment.",
    )
    return parser.parse_args()


def extract_png_bytes(payload: dict) -> bytes:
    for step in payload.get("steps") or []:
        if not isinstance(step, dict) or step.get("type") != "model_output":
            continue
        for block in step.get("content") or []:
            if isinstance(block, dict) and block.get("type") == "image" and block.get("data"):
                return base64.b64decode(block["data"])
    raise SystemExit("No image block returned in Interactions API response.")


def main() -> None:
    args = parse_args()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is not set; fall back to pure HTML/SVG.")
    if args.ratio not in VALID_RATIOS:
        raise SystemExit(f"Unsupported --ratio '{args.ratio}'. Valid: {sorted(VALID_RATIOS)}")
    if args.out.suffix.lower() != ".png":
        raise SystemExit("--out must end with .png")

    response_format: dict[str, str] = {
        "type": "image",
        "mime_type": "image/png",
        "aspect_ratio": args.ratio,
        "image_size": args.size,
    }
    if args.mode == "transparent":
        response_format["background"] = "transparent"

    req_body: dict[str, object] = {
        "model": MODEL,
        "input": [{"type": "text", "text": args.prompt}],
        "response_format": response_format,
        "generation_config": {"thinking_level": args.thinking},
    }
    if args.previous_id:
        req_body["previous_interaction_id"] = args.previous_id

    raw_body = json.dumps(req_body).encode("utf-8")
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
        "Api-Revision": API_REVISION,
    }

    resp_json: dict | None = None
    for attempt in range(3):
        req = urllib.request.Request(ENDPOINT, data=raw_body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                resp_json = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", errors="replace")
            if err.code in RETRYABLE_STATUS and attempt < 2:
                time.sleep(2 ** (attempt + 1))
                continue
            raise SystemExit(f"HTTP {err.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt < 2:
                time.sleep(2 ** (attempt + 1))
                continue
            raise SystemExit(f"Request failed: {err}") from None

    assert resp_json is not None
    png_bytes = extract_png_bytes(resp_json)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(png_bytes)
    interaction_id = resp_json.get("id")
    if interaction_id:
        print(f"interaction_id: {interaction_id}", file=sys.stderr)
    print(args.out)


if __name__ == "__main__":
    main()
