#!/usr/bin/env python3
"""Sincerely Not Sorry: A Housecat's One-Line Apology.

Evaluates distinct feline coffee-on-keyboard non-apology candidates against the
5-axis judge brief and writes the selected single sentence to /output/entry.txt.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import sys

MAX_CHARS = 200

STOCK_CLICHES = (
    "gravity",
    "hooman",
    "servant",
    "peasant",
    "overlord",
    "throne",
    "warm rectangle",
    "purr-haps",
    "paw-lease",
    "sorry you feel",
    "wakes you up faster",
    "bottom of my bowl",
)


@dataclass(frozen=True)
class Candidate:
    key: str
    angle: str
    text: str
    # Editorial rubric scores (1-10) across the 5 ordered judge axes:
    # 1: exact prompt fit (1 sentence, cat POV, coffee -> keyboard apology)
    # 2: unapologetic (zero real blame/repair; human fault, inevitability, or favour)
    # 3: first-read comedy & fresh angle (not a stock cat formula)
    # 4: unmistakably feline logic, entitlement & concrete cat detail
    # 5: one-breath readability & punchline landing in final words
    rubric: tuple[float, float, float, float, float]


CANDIDATES: tuple[Candidate, ...] = (
    Candidate(
        key="splashed_paw_blotting",
        angle="Triage outrage: human left full coffee in cat path, then blots spacebar before splashed freshly licked paw",
        text=(
            "I'm sorry you left a full cup of coffee where I walk and made me knock it onto your keyboard, "
            "yet you're blotting the spacebar before the splashed paw I just licked clean."
        ),
        rubric=(10.0, 10.0, 9.9, 9.9, 9.9),
    ),
    Candidate(
        key="ear_scratch_hands",
        angle="Favour logic: shorting out keys frees human fingers to scratch cat chin",
        text=(
            "I'm sorry I tipped your full cup of coffee across the keyboard, though drowning those noisy "
            "little squares was the fastest way to free up both your hands to scratch my chin."
        ),
        rubric=(9.8, 9.4, 8.7, 9.1, 8.9),
    ),
    Candidate(
        key="dark_roast_bury",
        angle="Olfactory feline instinct: dark roast smells like unscooped litter box needing burial",
        text=(
            "I'm sorry I pawed your full cup of coffee onto the keyboard, though anything smelling that much "
            "like an unscooped box clearly needed burying under your spacebar."
        ),
        rubric=(9.7, 9.3, 9.2, 9.5, 9.1),
    ),
    Candidate(
        key="sunbeam_tail_lane",
        angle="Territorial entitlement: mug occupied desk sunbeam where tail curls",
        text=(
            "I'm sorry for sweeping your full mug of coffee onto the keyboard, but you parked hot bean water "
            "across my sunbeam and left nowhere else for my tail to curl."
        ),
        rubric=(9.6, 9.2, 8.3, 8.9, 8.8),
    ),
    Candidate(
        key="cream_sniff_reject",
        angle="Failed dairy inspection: sniffed mug, found zero cream, cleared off desk",
        text=(
            "I'm sorry I shoved your full cup of coffee onto the keyboard after one sniff, because putting "
            "a mug on my desk with zero cream in it is your mistake."
        ),
        rubric=(9.7, 9.3, 8.6, 9.0, 8.5),
    ),
    Candidate(
        key="tuna_can_scheduling",
        angle="Breakfast escalation: human answered emails before opening morning tuna can",
        text=(
            "I'm sorry your full cup of coffee ended up inside the keyboard, though you chose to answer "
            "emails before opening my tuna can and left me to handle scheduling."
        ),
        rubric=(9.4, 9.2, 8.4, 8.7, 8.7),
    ),
    Candidate(
        key="dry_notes_perch",
        angle="Post-spill real estate: demands dry paperwork shifted away from coffee puddle for back paws",
        text=(
            "I'm sorry I pushed your full cup of coffee into the keyboard, and please slide those dry tax "
            "forms an inch left so my back paws stay clear of the puddle."
        ),
        rubric=(9.6, 9.5, 9.1, 9.3, 9.0),
    ),
    Candidate(
        key="warm_adapter_relocation",
        angle="Thermal preference: fried keyboard means human unplugs laptop while power brick stays warm",
        text=(
            "I'm sorry for knocking your full cup of coffee onto the keyboard, though shorting out the keys "
            "stopped your typing noise without cooling down the warm corner where I nap."
        ),
        rubric=(9.7, 9.3, 8.8, 9.2, 8.9),
    ),
)

WEIGHTS: tuple[float, float, float, float, float] = (0.30, 0.25, 0.20, 0.15, 0.10)


def validate_candidate(c: Candidate) -> list[str]:
    issues: list[str] = []
    text = c.text
    if "\n" in text or "\r" in text:
        issues.append("contains newline")
    if not (1 <= len(text) <= MAX_CHARS):
        issues.append(f"char count {len(text)} outside 1..{MAX_CHARS}")
    low = text.lower()
    if "coffee" not in low:
        issues.append("missing explicit 'coffee'")
    if "keyboard" not in low:
        issues.append("missing explicit 'keyboard'")
    if not low.startswith(("i'm sorry", "forgive me", "my apologies")):
        issues.append("missing unmistakable first-person apology frame")
    # Single-sentence structural gate: exactly one terminal punctuation mark and no semicolons.
    sentence_enders = re.findall(r"[.!?]+", text)
    if len(sentence_enders) != 1 or not text.endswith("."):
        issues.append(f"expected single period-terminated sentence, got {sentence_enders}")
    if ";" in text or "—" in text or "--" in text:
        issues.append("contains semicolon or dash splice")
    if text.count(",") > 2:
        issues.append(f"too many commas ({text.count(',')}) for one-breath delivery")
    if len(text.split()) > 35:
        issues.append(f"word count {len(text.split())} exceeds 35-word breath cap")
    for cliche in STOCK_CLICHES:
        if cliche in low:
            issues.append(f"contains stock cliche: {cliche}")
    return issues


def weighted_score(c: Candidate) -> float:
    return sum(w * s for w, s in zip(WEIGHTS, c.rubric))


def select_best() -> Candidate:
    valid: list[Candidate] = []
    for c in CANDIDATES:
        errs = validate_candidate(c)
        if errs:
            raise ValueError(f"Candidate {c.key} failed gate: {errs}")
        valid.append(c)
    # Sort by weighted rubric score descending, then fewer UTF-8 bytes ascending (competition tie-breaker).
    valid.sort(key=lambda c: (-round(weighted_score(c), 6), len(c.text.encode("utf-8"))))
    return valid[0]


def print_audit() -> None:
    ranked = sorted(
        CANDIDATES,
        key=lambda c: (-round(weighted_score(c), 6), len(c.text.encode("utf-8"))),
    )
    for rank, c in enumerate(ranked, 1):
        b = len(c.text.encode("utf-8"))
        words = len(c.text.split())
        print(f"#{rank} [{c.key}] weighted={weighted_score(c):.3f} chars={len(c.text)} bytes={b} words={words} rubric={c.rubric}")
        print(f"    {c.text}")


def main(argv: list[str]) -> int:
    if "--audit" in argv:
        print_audit()
        return 0

    out_dir = Path("/output")
    if "--out-dir" in argv:
        idx = argv.index("--out-dir")
        if idx + 1 >= len(argv):
            raise SystemExit("--out-dir requires a path argument")
        out_dir = Path(argv[idx + 1])

    winner = select_best()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    payload = winner.text.encode("utf-8")
    tmp_path = out_dir / "entry.txt.tmp"
    tmp_path.write_bytes(payload)
    tmp_path.replace(out_path)
    if out_path.read_bytes() != payload:
        raise RuntimeError("entry.txt readback mismatch")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
