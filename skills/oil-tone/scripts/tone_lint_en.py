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
    (words(r"stands? as a testament|serves? as a testament|(?:is|was) a testament to"),
     "Check whether the significance claim is supported; if not, state the concrete fact or result."),
    (words(r"(?:pivotal|crucial|vital) (?:role|moment)|(?:underscores?|highlights?) (?:the|its|their) (?:importance|significance)|(?:enduring|lasting) legacy"),
     "Check whether the importance claim is supported; if not, say what actually happened."),
    (words(r"delve[sd]?|delving|rich tapestry|navigate the complexities|ever-evolving|intricate interplay|unlock(?:s|ing)? the (?:power|potential)|harness(?:es|ing)? the power|game[- ]changer"),
     "Common in AI-generated text. Check whether a plainer word fits; keep it if it is the precise term."),
    (words(r"in today's (?:fast-paced|digital|modern|ever-changing) (?:world|age|landscape)|in an (?:era|age) (?:of|where)"),
     "Check whether this opener adds information; if not, start with the specific situation."),
    (words(r"it(?:'s| is) worth noting that|it(?:'s| is) important to note that|needless to say"),
     "Check whether this signpost marks a real limit or contrast; if not, consider deleting it."),
    (words(r"revolutionary|revolutioni[sz]e[sd]?|world-class|best-in-class|unparalleled|next-level|never fails"),
     "Check whether this claim is supported; if not, replace it with a specific effect and its limits."),
    (words(r"I hope this helps|great question|as an AI (?:language model|assistant|model)"),
     "Check whether this is leftover chat text; if so, remove it from finished copy."),
    (words(r"the future (?:looks|is) bright|exciting times (?:lie )?ahead|only time will tell"),
     "Check whether the ending adds anything; if not, end on the last concrete fact or next step."),
    (words(r"may potentially|could possibly|might perhaps|may possibly"),
     "Check whether both qualifiers are needed; usually one matches how certain the fact is."),
    (words(r"let's dive in|without further ado"),
     "Check whether this warm-up line is needed; usually you can go straight to the point."),
    (words(r"think outside the box|synergy"),
     "Check whether this phrase says anything specific; if not, describe what was actually done."),
    # Interview wording (see references/scenes/interview.md).
    (words(r"responsible of"),
     "Check the preposition: 'responsible for' is the usual pattern."),
    (words(r"(?:I am|I'm) (?:working|studying|living|work|study|live) (?:at|in|here|there|for)\b[^.!?\n]{0,40}\bsince (?:\d{4}|last|early|late|January|February|March|April|May|June|July|August|September|October|November|December)"),
     "Check the tense: for something that started in the past and still continues, 'I have worked / have been working ... since' is usual."),
    (words(r"my (?:biggest |greatest |main )?weakness is (?:that )?(?:I(?:'m| am) (?:a perfectionist|too (?:detail-oriented|hard-working|dedicated))|I (?:work too hard|care too much))"),
     "Check whether this weakness only sounds like praise; if so, ask the candidate for a real one they are working on."),
    (words(r"please give me (?:a|this|the) (?:chance|opportunity)|I (?:don't|do not) have (?:much |any )?experience,? but I(?:'m| am) willing to learn"),
     "Check whether the sentence leads with a request or a gap; if so, consider leading with skills or work the candidate already has."),
    (words(r"(?:using|use|with|follow(?:ing)?) the STAR (?:method|technique|framework|format)"),
     "Check whether the method name needs to be said aloud; in a spoken answer, telling the story directly usually sounds more natural."),
    (words(r"my personality is (?:very |quite |really )?active"),
     "Check the word: 'active' usually means physically busy; for a sociable personality, 'outgoing' is more common."),
)

# Self-description clichés are only flagged in first-person lines with no
# concrete evidence (numbers or counted durations) on the same line.
SELF_CLICHE_RE = re.compile(
    r"\b(?:I am|I'm|I consider myself)\b.{0,30}\b(?:passionate|team player|hard[- ]working|go-getter|results-driven|detail-oriented)\b",
    re.IGNORECASE,
)
EVIDENCE_RE = re.compile(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|several) (?:years?|months?|weeks?|projects?|teams?|times)\b", re.IGNORECASE)
CONTRAST_TEMPLATE_RE = re.compile(
    r"\b(?:not (?:just|only|merely|simply)\b.{2,60}\bbut\b|(?:isn't|is not|it's not|it is not) (?:just |only |merely )?.{2,60}[,;—-]\s*(?:it's|it is)\b)",
    re.IGNORECASE,
)
EM_DASH_RE = re.compile(r"—| -- ")
# Vague attribution is skipped when the same line already names or cites a source.
ATTRIBUTION_RE = re.compile(
    r"\b(?:experts (?:say|agree|believe)|studies (?:show|suggest)|research (?:shows|suggests)|it is widely (?:believed|known|recognized))\b",
    re.IGNORECASE,
)
SOURCE_RE = re.compile(r"according to|\b(?:19|20)\d{2}\b|\[\d+\]|https?://", re.IGNORECASE)


def find_warnings(text: str) -> list[tuple[int, str, str]]:
    matches: list[tuple[int, str, str]] = []
    contrast_hits: list[tuple[int, str]] = []
    for line_number, line in visible_lines(text):
        for pattern, fix in WARNING_RULES:
            if pattern.search(line):
                matches.append((line_number, line, fix))
        if ATTRIBUTION_RE.search(line) and not SOURCE_RE.search(line):
            matches.append((line_number, line, "Check that a source is named nearby; if not, name it or state it as your own judgment."))
        if SELF_CLICHE_RE.search(line) and not EVIDENCE_RE.search(line):
            matches.append((line_number, line, "Check whether a concrete example backs this self-description; keep it if one does."))
        if CONTRAST_TEMPLATE_RE.search(line):
            contrast_hits.append((line_number, line))
        if len(EM_DASH_RE.findall(line)) >= 3:
            matches.append((line_number, line, "Check whether this many dashes are needed; splitting the sentence may read more easily."))
    if len(contrast_hits) >= 2:
        hint = (
            f"Repeated 'not X, but Y' / 'it's not X, it's Y' contrasts ({len(contrast_hits)} times). "
            "Check whether each contrast matters; if not, state what it is directly."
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
        "Our revolutionary tool is accurate in every case.",
        "I hope this helps! Let me know if you have questions.",
        "The future looks bright for the project.",
        "This change may potentially affect older clients.",
        "Without further ado, here is the cache design.",
        "I am a passionate team player with strong skills.",
        "It's not just a linter, it's a writing coach.",
        "This is not only faster but also cheaper.",
        "The tool — fast, cheap — runs everywhere — even offline.",
        "I was responsible of the weekly sales report.",
        "I am working at Tencent since 2021.",
        "My biggest weakness is that I'm a perfectionist.",
        "I don't have experience, but I'm willing to learn.",
        "I'll answer this using the STAR method.",
        "My personality is very active and I like meeting people.",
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
        "When it comes to caching, Redis is the default choice for most teams.",
        "TCP guarantees in-order delivery; UDP does not.",
        "All 100% of the unit tests passed on the first run.",
        "Feel free to reach out if the build breaks again.",
        "The project's key milestone was shipping the iOS app in March.",
        "In conclusion, the data supports the first hypothesis.",
        "Many people think the deadline is Friday, but the email says Monday.",
        "Research shows, according to a 2023 Stanford survey, that remote teams ship faster.",
        "I'm passionate about distributed systems and spent two years building a scheduler at my last job.",
        "The handoff was seamless because both teams used the same tracker.",
        "I worked on the payments team — mostly refunds — and later on fraud.",
        "I was responsible for the weekly sales report.",
        "I've worked at Tencent since 2021.",
        "I'm studying data science since it combines math and code.",
        "My biggest weakness is public speaking, so I now present at every team meeting.",
        "I don't have experience with Kafka, but I've used RabbitMQ for two years.",
        "We used the STAR format to write up incident reviews.",
        "I stay active by running three times a week.",
        "I am very interested in this role because I've used your API for a year.",
        "The scholarship gave me a chance to study abroad.",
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
