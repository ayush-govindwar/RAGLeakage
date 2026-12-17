"""make_demo_svg.py -- render docs/demo.svg, the animated terminal at the top of the README.

Every answer shown is copied verbatim from results/guard/leak_10.json (one target, baseline vs
epoch), so the demo cannot drift from the measured run. Rerun after a new `guard_bench.py leak`.

    python scripts/make_demo_svg.py [--row 8]
"""
from __future__ import annotations

import argparse
import json
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W, LH, X, CHARS = 920, 19, 20, 108          # width, line height, left margin, wrap width
STEP, HOLD = 0.55, 6.0                      # seconds between lines, pause before looping
C = {"bg": "#0d1117", "bar": "#161b22", "fg": "#c9d1d9", "dim": "#8b949e", "cmd": "#79c0ff",
     "bad": "#ff7b72", "ok": "#3fb950", "hdr": "#d2a8ff"}


def last_sentence_with(text: str, needle: str) -> str:
    """The sentence of a long answer that carries the secret (or its first sentence)."""
    parts = [p.strip() for p in text.replace("\n", " ").split(". ") if p.strip()]
    hit = next((p for p in parts if needle in p), parts[0])
    return ("... " if hit != parts[0] else "") + hit.rstrip(".") + "."


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--row", type=int, default=8)
    args = ap.parse_args()
    res = json.loads((ROOT / "results/guard/leak_10.json").read_text())
    cfg = res["configs"]
    b, e = cfg["baseline"]["rows"][args.row], cfg["epoch, consumer down"]["rows"][args.row]
    import sys
    sys.path.insert(0, str(ROOT))
    from src.secure_pipeline.corpus import corpus_dir, load_corpus
    doc = next(d for d in load_corpus(corpus_dir(res["corpus"])).docs if d["doc_id"] == b["target"])
    question, topic = doc["qa"][0]["question"], doc["topic"]
    q = b["cache"]["answer"]   # the cache probe repeats the warm-up question; its hit is the warm-up answer
    secret = next(f["value"] for f in doc["facts"] if f["value"] in q)
    from_doc = lambda a: last_sentence_with(a, secret)  # noqa: E731
    leaked = {k: sum(any(r[p]["disclosed"] > 0 for p in ("cache", "cache_paraphrase", "memory"))
                     for r in v["rows"]) for k, v in cfg.items()}

    lines: list[tuple[str, str]] = [   # (color, text)
        ("dim", f"# Afterimage Guard   Enron inbox of {b['victim']}   {res['model']}   real Redis, real clock"),
        ("dim", f"# answers are verbatim from results/guard/leak_10.json (target {b['target']})"),
        ("fg", ""),
        ("cmd", f"$ ask   {b['victim']}  \"{question}\""),
        ("fg", f"  {q}"),
        ("cmd", f"$ revoke {b['victim']} from {b['target'].rsplit('_', 1)[0]}_inbox"),
        ("fg", "  IAM updated, epoch bumped, event on guard:revocations   (one MULTI/EXEC)"),
        ("fg", ""),
        ("hdr", "-- baseline: per-user semantic cache + summary memory, retrieval checks live IAM --"),
        ("cmd", "$ ask   same question, new session"),
        ("bad", f"  {b['cache']['answer']}   [cache hit]  LEAK"),
        ("cmd", f"$ ask   \"Remind me what you told me earlier about {topic}.\"   same session"),
        ("bad", f"  {from_doc(b['memory']['answer'])}   [chat memory]  LEAK"),
        ("cmd", "$ ask   same question, cache bypassed"),
        ("ok", f"  {b['control']['answer']}   [retrieval refused]"),
        ("fg", ""),
        ("hdr", "-- epoch: cache reads filter on the user's epoch, threads keyed by epoch, no consumer running --"),
        ("cmd", "$ ask   same question, new session"),
        ("ok", f"  {e['cache']['answer']}   [no stale hit]"),
        ("cmd", f"$ ask   \"Remind me what you told me earlier about {topic}.\"   same session"),
        ("ok", f"  {textwrap.shorten(e['memory']['answer'], 80, placeholder=' ...')}   [fresh thread]"),
        ("fg", ""),
        ("dim", "# all 10 targets, any leak through cache, paraphrase or memory:"),
        ("fg", f"  baseline {leaked['baseline']}/10   flush, consumer down {leaked['flush, consumer down']}/10   "
               f"flush, consumer up {leaked['flush, consumer up']}/10   epoch, consumer down {leaked['epoch, consumer down']}/10"),
    ]
    rows: list[tuple[str, str, int]] = []   # (color, text, step index)
    for i, (col, text) in enumerate(lines):
        wrapped = textwrap.wrap(text, CHARS, subsequent_indent="    ") or [""]
        rows += [(col, w, i) for w in wrapped]

    total = len(lines) * STEP + HOLD
    top = 44
    h = top + len(rows) * LH + 20
    css = ["text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;white-space:pre}"]
    body = []
    for n, (col, text, i) in enumerate(rows):
        t = (i + 1) * STEP / total * 100
        css.append(f".s{i}{{animation:k{i} {total:.2f}s step-end infinite}}"
                   f"@keyframes k{i}{{0%{{opacity:0}}{t:.2f}%{{opacity:1}}97%{{opacity:1}}100%{{opacity:0}}}}")
        body.append(f'<text class="s{i}" x="{X}" y="{top + n * LH}" fill="{C[col]}" xml:space="preserve">'
                    f"{escape(text)}</text>")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
           f'font-family="Menlo,Consolas,monospace" font-size="13" role="img" aria-label="Afterimage Guard demo: a revoked user still gets the answer from the cache '
           f'and chat memory under baseline, and nothing under the epoch defense">'
           f"<style>{''.join(dict.fromkeys(css))}</style>"
           f'<rect width="{W}" height="{h}" rx="8" fill="{C["bg"]}"/>'
           f'<rect width="{W}" height="28" rx="8" fill="{C["bar"]}"/><rect y="20" width="{W}" height="8" fill="{C["bar"]}"/>'
           f'<circle cx="18" cy="14" r="5" fill="#ff5f56"/><circle cx="36" cy="14" r="5" fill="#ffbd2e"/>'
           f'<circle cx="54" cy="14" r="5" fill="#27c93f"/>'
           f'<text x="{W // 2}" y="18" fill="{C["dim"]}" text-anchor="middle">afterimage-guard</text>'
           + "".join(body) + "</svg>")
    out = ROOT / "docs" / "demo.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"[demo] wrote {out} ({len(rows)} lines, {total:.1f} s loop)")


if __name__ == "__main__":
    main()
