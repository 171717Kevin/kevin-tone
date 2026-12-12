# kevin-tone

中文 | [English](./README.en.md)

kevin-tone 是一个写作规范 Skill，帮 AI 把中文或英文文案写得自然、易读、通顺、清楚，同时不编造事实。适用于博客、口播、演讲稿、面试稿、PPT 文案、网站与产品介绍、个人简介、公众号和社交帖子。

本项目基于 [oil-oil/oil-tone](https://github.com/oil-oil/oil-tone) 修改，按 MIT 协议使用。

## 它会检查什么

- 事实是否来自现有材料，第一人称经历是否有依据。
- 用词是否是日常会说的话，有没有装腔词、生造俚语、绕弯比喻和含糊动作。
- 句子和段落的因果、步骤是否完整，有没有英文直译腔和“不是 A，而是 B”这类模板句。
- “的”“了”等虚词是否为了压缩或显得书面被删掉。
- 标题是否直接说明内容，段落和列表是否过长、是否重复。
- 局部改动后，标题、摘要和总结是否还和正文一致。

## 安装

先把仓库克隆到本地：

```bash
git clone https://github.com/171717Kevin/kevin-tone.git ~/Projects/kevin-tone
```

再用符号链接把里面的 `skills/oil-tone` 文件夹装到 Claude Code 和 Codex。链接的是这一层文件夹，不是仓库根目录：

```bash
ln -s ~/Projects/kevin-tone/skills/oil-tone ~/.claude/skills/kevin-tone
ln -s ~/Projects/kevin-tone/skills/oil-tone ~/.codex/skills/kevin-tone
```

文件夹名保留 `oil-tone`，是为了以后同步原作者的更新时少出冲突。

## 使用

```text
使用 $kevin-tone，把这份产品介绍改成可以直接发布的中文成稿。
```

```text
使用 $kevin-tone，按照我的材料写一篇博客。不要编造个人经历。
```

```text
使用 $kevin-tone，把这段面试自我介绍改得自然一点，我要当面说。
```

在 Claude Code 里也可以直接说“用 kevin-tone 改一下这段文字”。

## 自定义规则

我自己的规则写在 `skills/oil-tone/references/overrides.md`，优先级高于 `SKILL.md` 原文。要删减或调整原作者的规则时，在这个文件里写“忽略”或“改为”，尽量不直接改 `SKILL.md`。

## 面试稿

写或改面试里要说出口的文字时，Skill 会额外读 `skills/oil-tone/references/scenes/interview.md`。适用于自我介绍、项目经历、行为面试回答、「为什么选这家公司」，中英文都支持。

它只管怎么说：说出来自然、可信、不夸大、没有背稿感，长度适合当面说。比如空泛的自我评价、把「参与」说成「主导」、通篇「我们」听不出本人做了什么、动机回答像客套话，以及英文里常见的搭配和时态问题。只在确实会出问题的地方提醒，原稿缺的数字和经历会留给你补，不替你编。

讲什么、按什么结构讲（开头怎么设计、STAR 怎么排、挑哪段经历）不归这个 Skill 管，改写时会保持原稿的结构。

## 检查脚本

Skill 自带三个只用 Python 标准库的检查脚本，会标出值得复核的套话和夸张词，不会自动改写：

- `tone_lint.py` 检查中文，来自原作者，保持原样。
- `tone_lint_zh.py` 检查中文，包含原作者的全部规则，再补充了宏大判断、官样腔、口号式收尾、「进行 + 动词」、翻译腔连接词、模型残留、自我介绍套话，以及面试里的动机客套话、夸自己式的缺点、请求语气等检查。补充规则参考了 [qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei)、[humanizer-zh](https://github.com/ai-zixun/humanizer-zh) 和 [hanyu-skill](https://github.com/694410194/hanyu-skill)，只收录误报少的短语。
- `tone_lint_en.py` 检查英文，是本项目新增的，规则参考了维基百科的 [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)、[write-good](https://github.com/btford/write-good) 和 [proselint](https://github.com/amperser/proselint)，比如空泛的重要性说法、`delve` 这类常见 AI 用词、模糊归因、聊天残留、自我介绍里的套话，以及面试稿里常见的搭配和时态问题（如 `responsible of`）。

```bash
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint_zh.py draft.md
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint_en.py draft.md
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint_en.py --self-test
```

脚本不能判断事实是否可靠，最终仍以通读为准。

## 仓库结构

```text
kevin-tone/
├── skills/oil-tone/
│   ├── agents/openai.yaml        # Codex 显示名和默认提示
│   ├── references/overrides.md   # 我的自定义规则
│   ├── references/scenes/interview.md  # 面试稿的表达规则
│   ├── scripts/tone_lint.py      # 中文检查脚本（原作者）
│   ├── scripts/tone_lint_zh.py   # 中文检查脚本（原规则 + 补充规则）
│   ├── scripts/tone_lint_en.py   # 英文检查脚本
│   └── SKILL.md                  # 原作者的写作规范
├── LICENSE
├── README.md
└── README.en.md
```

## License

[MIT](./LICENSE)
