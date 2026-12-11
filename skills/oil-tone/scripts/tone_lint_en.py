#!/usr/bin/env python3
"""Suggest English wording to review in context.

kevin-tone addition. Rule ideas draw on the public checklists of
Wikipedia "Signs of AI writing", write-good (MIT) and proselint (BSD-3);
the patterns and messages here are written from scratch.
"""

from __future__ import annotations

import argparse
import re

from tone_lint import read_text, visible_lines


Rule = tuple[re.Pattern[str], str]


def words(pattern: str) -> re.Pattern[str]:
    return re.compile(rf"\b(?:{pattern})\b", re.IGNORECASE)


WARNING_RULES: tuple[Rule, ...] = (
    (words(r"stands? as a|serves? as a (?:testament|reminder)|(?:is|was) a testament to|a testament to"),
     "Significance inflation. State the concrete fact or result instead."),
    (words(r"(?:pivotal|crucial|vital|key|significant) (?:role|moment|milestone)|(?:underscores?|highlights?) (?:the|its|their) (?:importance|significance)|(?:enduring|lasting) legacy"),
     "Check whether the importance claim is supported; otherwise say what actually happened."),
    (words(r"delve[sd]?|delving|tapestry|realm|embark(?:s|ed)? on|navigate the complexities|ever-evolving|multifaceted|intricate interplay|seamless(?:ly)?|game[- ]changer|cutting[- ]edge|unlock(?:s|ing)? the (?:power|potential)|harness(?:es|ing)? the power"),
     "Common AI vocabulary. Use the plain word for the specific thing or action."),
    (words(r"in today's (?:fast-paced|digital|modern|ever-changing) (?:world|age|landscape)|in an (?:era|age) (?:of|where)|in the (?:modern|digital) (?:era|age)"),
     "Stock opener. Start with the specific situation or skip the background."),
    (words(r"it(?:'s| is) worth noting that|it(?:'s| is) important to (?:note|remember) that|needless to say|at the end of the day|when it comes to"),
     "Filler signpost. Delete it unless it marks a real limit or contrast."),
    (words(r"experts (?:say|agree|believe)|studies (?:show|suggest)|research (?:shows|suggests)|many people (?:believe|think|say)|it is widely (?:believed|known|recognized)|some (?:say|argue)"),
     "Vague attribution. Name the source, or state it as your own judgment."),
    (words(r"revolutionary|revolutioni[sz]e[sd]?|world-class|best-in-class|unparalleled|unmatched|next-level|100%|never fails|guaranteed"),
     "Hype or absolute claim. Replace with a specific, supported effect and its limits."),
    (words(r"I hope this helps|let me know if|great question|certainly!|as an AI|feel free to"),
     "Chat residue. Remove it from finished copy."),
    (words(r"the future (?:looks|is) bright|exciting times (?:lie )?ahead|only time will tell|in conclusion|to sum up"),
     "Generic ending. End when the content is done, or close with a concrete next step."),
    (words(r"may potentially|could possibly|might perhaps|may possibly"),
     "Stacked hedges. Keep one qualifier that matches how certain the fact is."),
    (words(r"simply put|in simple terms|let's dive in|let's break (?:it|this) down|without further ado"),
     "Self-labeling or warm-up line. Go straight to the point."),
    (words(r"passionate about|team player|hard[- ]working|go-getter|think outside the box|synergy|results-driven|detail-oriented"),
     "Self-description cliché. Replace with a specific example of what you did."),
)

CONTRAST_TEMPLATE_RE = re.compile(
    r"\b(?:not (?:just|only|merely|simply)\b.{2,60}\bbut\b|(?:isn't|is not|it's not|it is not) (?:just |only |merely )?.{2,60}[,;—-]\s*(?:it's|it is)\b)",
    re.IGNORECASE,
)
EM_DASH_RE = re.compile(r"—| -- ")


def find_warnings(text: str) -> list[tuple[int, str, str]]:
    matches: list[tuple[int, str, str]] = []
    contrast_hits: list[tuple[int, str]] = []
    for line_number, line in visible_lines(text):
        for pattern, fix in WARNING_RULES:
            if pattern.search(line):
                matches.append((line_number, line, fix))
        if CONTRAST_TEMPLATE_RE.search(line):
            contrast_hits.append((line_number, line))
        if len(EM_DASH_RE.findall(line)) >= 2:
            matches.append((line_number, line, "Several dashes in one sentence. Split it or use commas and periods."))
    if len(contrast_hits) >= 2:
        hint = (
            f"Repeated 'not X, but Y' / 'it's not X, it's Y' contrasts ({len(contrast_hits)} times). "
            "Unless the contrast matters, state what it is directly."
        )
        matches.extend((line_number, line, hint) for line_number, line in contrast_hits)
    matches.sort(key=lambda item: item[0])
    return matches


def self_test() -> int:
    bad = "\n".join((
        "The new release stands as a testament to the team's hard work.",
        "This update played a pivotal role in our growth.",
        "Let's delve into the rich tapestry of design systems.",
        "In today's fast-paced world, teams need to move quickly.",
        "It's worth noting that the API changed last week.",
        "Experts agree that this approach is more reliable.",
        "Our revolutionary tool is 100% accurate.",
        "I hope this helps! Let me know if you have questions.",
        "The future looks bright for the project.",
        "This change may potentially affect older clients.",
        "Simply put, the cache stores recent results.",
        "I am a passionate team player with strong skills.",
        "It's not just a linter, it's a writing coach.",
        "This is not only faster but also cheaper.",
        "The tool — fast, cheap — runs everywhere — even offline.",
    ))
    good = "\n".join((
        "After the March 2025 API update, old clients could no longer sign in.",
        "A report from Tsinghua University shows response time fell by 12% in the sample.",
        "The product supports batch processing and offline mode.",
        "This change may affect older clients.",
        "Set the container width to 100 percent so it wraps on narrow screens.",
        "I led a team of four and cut build time from 20 to 6 minutes.",
        "The script reads the file and prints each warning on its own line.",
        "It is not ready yet, so we kept the old endpoint.",
    ))
    warning_lines = {line_number for line_number, _, _ in find_warnings(bad)}
    expected = set(range(1, len(bad.splitlines()) + 1))
    false_positives = find_warnings(good)
    if warning_lines != expected or false_positives:
        print("FAIL  English tone lint self-test")
        print(f"      missed lines: {sorted(expected - warning_lines)}")
        for warning in false_positives:
            print(f"      false positive: {warning}")
        return 1
    print("PASS  English tone lint self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Suggest English wording to review in context.")
    parser.add_argument("files", nargs="*", help="UTF-8 files to scan, or - for stdin")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if not args.files:
        parser.error("provide one or more files, or use --self-test")
    warned = False
    for name in args.files:
        for line_number, line, fix in find_warnings(read_text(name)):
            print(f"WARN  {name}:{line_number}: {line}\n      {fix}")
            warned = True
    if not warned:
        print("PASS  no wording hints")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
