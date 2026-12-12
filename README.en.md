# kevin-tone

[中文](./README.md) | English

kevin-tone is a writing-style skill for AI agents. It helps them write Chinese or English copy that reads naturally and clearly, without making up facts. Use it for blog posts, scripts, speeches, interview answers, slide text, website and product descriptions, bios, and social posts.

This project is modified from [oil-oil/oil-tone](https://github.com/oil-oil/oil-tone) under the MIT License.

## What it checks

- Every fact comes from the material you provide, and first-person experiences are backed by it.
- Words are ones people actually use, without jargon, invented slang, roundabout metaphors, or vague verbs.
- Sentences and paragraphs keep their causes and steps complete, without translated-sounding phrasing or "not A, but B" templates.
- Headings say what the section covers; paragraphs and lists stay short and don't repeat each other.
- After a partial edit, titles, summaries, and conclusions still match the body.

## Install

Clone the repository:

```bash
git clone https://github.com/171717Kevin/kevin-tone.git ~/Projects/kevin-tone
```

Then symlink the inner `skills/oil-tone` folder (not the repository root) into Claude Code and Codex:

```bash
ln -s ~/Projects/kevin-tone/skills/oil-tone ~/.claude/skills/kevin-tone
ln -s ~/Projects/kevin-tone/skills/oil-tone ~/.codex/skills/kevin-tone
```

The folder keeps the name `oil-tone` so that pulling updates from the original project causes fewer conflicts.

## Usage

```text
Use $kevin-tone to turn this product description into publish-ready copy.
```

```text
Use $kevin-tone to write a blog post from my notes. Don't invent personal experiences.
```

```text
Use $kevin-tone to make this interview self-introduction sound natural. I'll be saying it out loud.
```

## Custom rules

My own rules live in `skills/oil-tone/references/overrides.md` and take priority over `SKILL.md`. To drop or change an original rule, add an "ignore" or "change to" entry there instead of editing `SKILL.md` directly.

## Interview answers

When writing or editing anything said aloud in an interview, the skill also reads `skills/oil-tone/references/scenes/interview.md`. This covers self-introductions, project stories, behavioral answers, and "why this company", in Chinese and English.

It only handles how things are said: natural, credible, not overstated, not memorized-sounding, and short enough to say aloud. Examples include vague self-praise, "took part in" inflated to "led", "we" everywhere so the candidate's own work is unclear, generic motivation lines, and common English collocation and tense errors. It flags only what would actually cause a problem, and leaves missing numbers and experiences for you to fill in instead of inventing them.

What to say and how to structure it (the opening, STAR order, which story to pick) is outside this skill; rewrites keep the original structure.

## Lint script

The skill includes three lint scripts that use only the Python standard library. They flag clichés and exaggerated wording for review and never rewrite text:

- `tone_lint.py` checks Chinese and comes unchanged from the original project.
- `tone_lint_zh.py` checks Chinese with all the original rules plus extra checks for grand claims, bureaucratic and marketing phrasing, slogan endings, nominalized verbs, translated-sounding connectors, model residue, self-introduction clichés, and interview patterns such as generic motivation lines, weaknesses that are really praise, and pleading requests. The extra rules draw on [qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei), [humanizer-zh](https://github.com/ai-zixun/humanizer-zh) and [hanyu-skill](https://github.com/694410194/hanyu-skill), and keep only low-noise phrases.
- `tone_lint_en.py` checks English and is new in this project. Its rules draw on Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [write-good](https://github.com/btford/write-good) and [proselint](https://github.com/amperser/proselint): inflated significance, common AI words such as `delve`, vague attribution, chat residue, self-description clichés, and common interview collocation and tense errors such as `responsible of`.

```bash
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint_zh.py draft.md
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint_en.py draft.md
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint_en.py --self-test
```

Neither script can verify facts; a full read-through is still the final check.

## License

[MIT](./LICENSE)
