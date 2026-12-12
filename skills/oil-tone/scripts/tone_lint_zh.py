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
    (re.compile(r"(?:颠覆性|彻底颠覆|革命性|划时代|里程碑式|具有里程碑(?:式的?)?意义|重塑(?:了)?(?:整个)?(?:行业|格局))"),
     "确认这个宏大判断是否有材料支持；没有支持时，改写成具体机制、对象和后果。"),
    (re.compile(r"(?:持续深化|全面推进|积极探索|取得(?:了)?显著成效|高质量发展|打造(?:了)?.{0,6}闭环|全方位赋能)"),
     "确认是否只是官样或营销套话；有具体动作和指标就改写成动作和指标，没有再考虑删掉。"),
    (re.compile(r"(?:未来已(?:经)?到来|(?:真正的)?变革才刚刚开始|开启(?:了)?一个全新的?时代)"),
     "确认结尾是否只是口号；若是，停在最后一个有信息的事实、判断或下一步上。"),
    (re.compile(r"(?:下面|接下来|本文)(?:我们?)?(?:将|会)?从.{0,6}(?:几|[二三四五两]|多)个?(?:方面|维度|角度|层面)|基于(?:你|您)的需求|当我们谈论"),
     "确认这句预告对读者是否有导航作用；短文通常可以直接进入内容。"),
    (re.compile(r"(?:看似|表面上看?).{1,20}(?:本质上|实则)"),
     "确认前后两部分是否有事实支撑；只是在制造揭示感时，直接写结论。"),
    (re.compile(r"进行(?:了)?(?:深入|全面|系统|充分)的?(?:分析|探讨|研究|优化|调整|讨论|沟通)"),
     "确认修饰语是否有依据；通常可以直接写成「深入分析」这类动词短语。"),
    (re.compile(r"(?:基于此|从某种意义上(?:说|来说|讲)|使得.{1,12}得以)"),
     "确认这个连接是否必要；能删就删，或调整句序让关系自然出现。"),
    (re.compile(r"(?:接住|托住|击穿|拿捏)(?:了)?.{0,4}(?:情绪|观点|思考|焦虑|需求|期待)"),
     "确认搭配是否自然；不自然时换成原意内的普通动词，或直接写结果。"),
    (re.compile(r"(?:下一篇(?:文章)?(?:会|将)|接下来(?:我们)?(?:将|会)(?:继续|深入)+(?:探讨|讲|介绍|展开))"),
     "确认这句是否只在为下一节做预告；若是，改为本节的结论或限制。"),
    (re.compile(r"(?:作为(?:一个)?\s*(?:AI|人工智能)\s*(?:语言模型|助手|模型)(?![训开工设])|截至我的知识|我的训练数据)"),
     "确认是否是模型回复的残留；是的话从成稿中删除。"),
    # Interview wording (see references/scenes/interview.md).
    (re.compile(r"贵(?:公司|司)[^。！？\n]{0,10}(?:行业(?:的)?(?:标杆|领先|龙头|领军)|平台(?:很|非常)?大|知名度(?:很|非常)?高|发展前景(?:很|非常)?(?:广阔|好)|一直(?:很|非常)?(?:吸引|向往))"),
     "确认把公司名换掉后这句是否仍然成立；成立时，看整段有没有说出岗位、产品或业务里的具体原因，有就保留这句。"),
    (re.compile(r"(?:缺点|不足|弱点)(?:是|就是|可能是)[^。！？\n]{0,6}(?:太|过于)(?:追求完美|较真|认真|努力|拼|负责)"),
     "确认这个缺点听起来是不是只在夸自己；是的话，提醒候选人换成一个真实、正在改进的问题。"),
    (re.compile(r"(?:请|希望)(?:贵公司|贵司|您|你们)?(?:能)?给我一(?:个|次)机会"),
     "确认这句的重心是否落在请求上；需要时把重心换成已有的能力或做过的事。"),
    (re.compile(r"(?:用|按照?|根据)\s*STAR\s*(?:法则|方法|原则|模型|结构)?\s*(?:来)?(?:回答|讲|说|介绍)"),
     "确认是否需要把方法名说出口；口头回答直接讲事情通常更自然。"),
)

# Self-description clichés are only flagged in first-person lines with no
# concrete evidence (numbers, durations, counts) on the same line.
SELF_CLICHE_RE = re.compile(r"(?:我|本人)[^。！？\n]{0,12}(?:吃苦耐劳|抗压能力强|学习能力强|具备良好的(?:沟通|团队|学习)|团队合作精神|积极乐观|认真负责)")
EVIDENCE_RE = re.compile(r"[0-9０-９]|[一二两三四五六七八九十百千万几半]+(?:年|次|项|月|周|天|倍|轮)|[两三四五六七八九十几]+个")
HAMMER_RE = re.compile(r"(?:本质上|归根结底|说到底|真正重要的是)")


def find_warnings(text: str) -> list[tuple[int, str, str]]:
    matches = find_matches(text, WARNING_RULES + EXTRA_RULES)
    hammer_hits: list[tuple[int, str]] = []
    for line_number, line in visible_lines(text):
        if HAMMER_RE.search(line):
            hammer_hits.append((line_number, line))
        if SELF_CLICHE_RE.search(line) and not EVIDENCE_RE.search(line):
            matches.append((line_number, line, "确认这个自我评价后面有没有具体经历支撑；有就保留，没有再考虑补一件具体经历。"))
    if len(hammer_hits) >= 3:
        hint = (
            f"「本质上 / 归根结底 / 说到底 / 真正重要的是」全文出现 {len(hammer_hits)} 处。"
            "单用没问题；用密了时，确认每处是否都需要，能写成具体机制或后果的就改写。"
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
        "我是一个认真负责、学习能力强的人。",
        "在当今快速变化的时代下，团队需要保持敏捷。",
        "贵公司是行业标杆，一直很吸引我。",
        "我的缺点是太追求完美。",
        "希望贵公司能给我一个机会。",
        "下面我用 STAR 法则来回答这个问题。",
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
        "这个方案——尽管简单——效果不错。",
        "项目的第一个里程碑是 3 月底上线登录功能。",
        "这场战争对欧洲格局产生了深远影响。",
        "我们接入了全链路追踪，能看到每个请求经过的服务。",
        "他工作认真负责，三年里没有漏过一次值班。",
        "我工作认真负责，三年里没有漏过一次值班。",
        "我学习能力强，半年内自学了 Python 并上线了两个小工具。",
        "接下来我们将介绍第二种安装方式。",
        "这个里程碑意义重大，团队为此加班了一个月。",
        "作为一个 AI 产品经理，我每天要和算法团队对齐需求。",
        "团队对方案进行了讨论，最后决定先做移动端。",
        "在这一背景下，公司决定裁撤海外团队。",
        "这只是开始，后面还有两轮面试。",
        "iPhone 颠覆了当时的手机行业。",
        "测试覆盖率达到 100%，但这不代表没有缺陷。",
        "我投贵公司，是因为去年用过你们开源的调度框架。",
        "贵公司的面试流程我已经在官网看过了。",
        "我的缺点是公开讲话容易紧张，现在每周在组会上练一次。",
        "这次实习给了我一个机会接触线上系统。",
        "我们组复盘时也会参考 STAR 法则整理案例。",
        "这个方案的缺点是太依赖单台服务器。",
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
