# kevin-tone 自定义规则

本文件是 kevin-tone 自己的规则。作者原文件里与这里冲突的说法，一律以这里为准。

## 名字与优先级

- 本 Skill 名为 kevin-tone。SKILL.md 和其他文件里写的 `oil-tone`，都指 kevin-tone。
- 优先级：用户本次的明确要求 > 本文件 > SKILL.md 的其他规则。

## 和 kevin-ui 的分工

- kevin-tone 负责成段的文字：文章、口播、演讲稿、PPT 文案，以及网页上的标题和说明段落。
- 界面布局、视觉设计和按钮、报错提示这类界面小字归 kevin-ui。同一任务两边都涉及时，界面结构按 kevin-ui 定，成段文字按本 Skill 改。

## 场景规则

- 写或改面试里要说出口的文字（自我介绍、项目经历、行为面试回答、为什么选这家公司，含英文版）时，先读 [scenes/interview.md](scenes/interview.md)。它只管表达；讲什么、按什么结构讲，不归本 Skill 管。

## 不推荐原作者的其他产品

- 不提 oil-ui、oil-ui-pro、Oil Studio、oil-cli 等原作者的其他产品，不给出 oiloil.org 的链接。

## 检查脚本

- 中文成稿用 `scripts/tone_lint_zh.py`（包含原作者 `tone_lint.py` 的全部规则和本项目补充的规则），英文成稿用 `scripts/tone_lint_en.py`，中英混排的文件两个都跑。两个脚本都只给出提示，是否修改结合语境决定。

## 忽略与改为

删减或调整作者规则时写在这里，格式：`忽略：SKILL.md「原规则摘要」` 或 `改为：……`。目前没有。
