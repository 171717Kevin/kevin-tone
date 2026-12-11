#!/usr/bin/env python3
"""Suggest Chinese wording to review: original rules plus kevin-tone additions.

kevin-tone addition. It runs every rule in tone_lint.py (unchanged, from the
original author) and adds a small set of extra checks. Ideas come from the
MIT-licensed projects LifelongLazyLearner/qu-ai-wei, ai-zixun/humanizer-zh and
694410194/hanyu-skill; the patterns and messages are written from scratch.
Following hanyu-skill's benchmark, only high-precision phrases are added:
long word lists catch as much human writing as AI writing.
"""

from __future__ import annotations

import argparse
import re

from tone_lint import WARNING_RULES, find_matches, read_text, visible_lines


Rule = tuple[re.Pattern[str], str]

EXTRA_RULES: tuple[Rule, ...] = (
    (re.compile(r"(?:颠覆(?:性|了)?|革命性|划时代|里程碑式?|深远(?:的)?影响|重塑(?:了)?(?:整个|行业|格局))"),
     "宏大判断。确认材料是否支持；没有支持时改写成具体机制、对象和后果。"),
    (re.compile(r"(?:持续深化|全面推进|积极探索|取得(?:了)?显著成效|高质量发展|打造(?:了)?.{0,6}闭环|全链路|全方位赋能)"),
     "官样或营销腔。有具体动作和指标就直接写出来，没有就删掉。"),
    (re.compile(r"(?:未来已(?:经)?到来|这(?:才)?只是(?:一个)?开始|(?:真正的)?变革才刚刚开始|一个全新的?时代)"),
     "口号式收尾。停在最后一个有信息的事实、判断或下一步上。"),
    (re.compile(r"(?:下面|接下来|本文)(?:我们?)?(?:将|会)?从.{0,6}(?:几|[二三四五两]|多)个?(?:方面|维度|角度|层面)|基于(?:你|您)的需求|当我们谈论"),
     "开头复述任务或预告结构。直接进入事实、问题或结论。"),
    (re.compile(r"(?:看似|表面上看?).{1,20}(?:本质上|实则|实际上|背后)"),
     "「看似 X，本质 Y」式揭示。先让事实建立关系，再直接写结论。"),
    (re.compile(r"进行(?:了)?(?:深入|全面|系统|充分)?的?(?:分析|探讨|研究|优化|调整|讨论|沟通)"),
     "「进行 + 动词」把动作名词化了。通常直接写动词，如「分析」「优化」。"),
    (re.compile(r"(?:基于此|从某种意义上(?:说|来说|讲)|在这一?(?:大)?背景下|使得.{1,12}得以)"),
     "翻译腔连接词。能删就删，或调整句序让关系自然出现。"),
    (re.compile(r"(?:接住|托住|击穿|拿捏)(?:了)?.{0,4}(?:情绪|观点|思考|焦虑|需求|期待)"),
     "心理动作直译或网络流行搭配。换成原意内的普通动词，或直接写结果。"),
    (re.compile(r"(?:下一篇(?:文章)?(?:会|将)|接下来(?:我们)?(?:将|会)(?:继续)?(?:深入)?(?:探讨|讲|介绍|展开))"),
     "预告式收尾。改为本节的结论、限制或具体场景。"),
    (re.compile(r"(?:作为(?:一个)?\s*(?:AI|人工智能)\s*(?:语言模型|助手|模型)?|截至我的知识|我的训练数据)"),
     "模型残留。从成稿中删除。"),
    (re.compile(r"(?:吃苦耐劳|抗压能力强|学习能力强|具备良好的(?:沟通|团队|学习)|团队合作精神|积极乐观|认真负责)"),
     "自我介绍套话。换成一件能说明这一点的具体经历。"),
)

HAMMER_RE = re.compile(r"(?:本质上|归根结底|说到底|真正重要的是)")
DASH_RE = re.compile(r"——")


def find_warnings(text: str) -> list[tuple[int, str, str]]:
    matches = find_matches(text, WARNING_RULES + EXTRA_RULES)
    hammer_hits: list[tuple[int, str]] = []
    for line_number, line in visible_lines(text):
        if HAMMER_RE.search(line):
            hammer_hits.append((line_number, line))
        if len(DASH_RE.findall(line)) >= 2:
            matches.append((line_number, line, "一句里有多个破折号。先改句法，再按功能选标点。"))
    if len(hammer_hits) >= 3:
        hint = (
            f"「本质上 / 归根结底 / 说到底 / 真正重要的是」全文出现 {len(hammer_hits)} 处。"
            "单用没问题，用密了会像反复按下判断按钮；改成具体机制或后果。"
        )
        matches.extend((line_number, line, hint) for line_number, line in hammer_hits)
    matches.sort(key=lambda item: item[0])
    return matches


def self_test() -> int:
    bad = "\n".join((
        "这一能力将彻底颠覆内容产业，带来革命性变化。",
        "公司持续深化 AI 战略，全面推进多业务场景落地。",
        "未来已经到来，这只是开始。",
        "下面我将从三个方面介绍这个工具。",
        "看似只是一个插件，本质上是一套新的工作流。",
        "我们对日志进行了深入的分析。",
        "基于此，团队调整了发布节奏。",
        "好的文案要能接住读者的情绪。",
        "接下来我们将继续探讨部署问题。",
        "作为一个 AI 语言模型，我无法访问实时数据。",
        "本人吃苦耐劳，抗压能力强。",
        "这个方案——尽管简单——效果不错。",
        "在当今快速变化的时代下，团队需要保持敏捷。",
    ))
    hammer_bad = "\n".join((
        "本质上，这是一个调度问题。",
        "归根结底，成本决定了方案。",
        "说到底，用户只关心速度。",
    ))
    good = "\n".join((
        "2025 年 3 月接口升级后，旧版客户端无法继续登录。",
        "我把构建时间从 20 分钟降到了 6 分钟。",
        "这个方案本质上是一个缓存，只是换了存储位置。",
        "我们先分析日志，再决定要不要回滚。",
        "实习期间我负责客服机器人的知识库，三个月里把答对率从 62% 提到 81%。",
        "下一步是把脚本接进 CI。",
        "他抬手接住了掉下来的杯子。",
    ))
    bad_lines = {n for n, _, _ in find_warnings(bad)}
    hammer_lines = {n for n, _, _ in find_warnings(hammer_bad)}
    false_positives = find_warnings(good)
    ok = (
        bad_lines == set(range(1, len(bad.splitlines()) + 1))
        and hammer_lines == {1, 2, 3}
        and not false_positives
    )
    if not ok:
        print("FAIL  Chinese tone lint (kevin-tone) self-test")
        print(f"      missed lines: {sorted(set(range(1, len(bad.splitlines()) + 1)) - bad_lines)}")
        print(f"      hammer lines: {sorted(hammer_lines)}")
        for warning in false_positives:
            print(f"      false positive: {warning}")
        return 1
    print("PASS  Chinese tone lint (kevin-tone) self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Suggest Chinese wording to review (original + kevin-tone rules).")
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
