# kevin-tone

[中文](./README.md) | English

kevin-tone is a writing-style skill for AI agents. It helps them write Chinese or English copy that reads naturally and clearly, without making up facts. Use it for blog posts, scripts, speeches, slide text, website and product descriptions, bios, and social posts.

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
git clone https://github.com/KevinLi2004628/kevin-tone.git ~/Projects/kevin-tone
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

## Custom rules

My own rules live in `skills/oil-tone/references/overrides.md` and take priority over `SKILL.md`. To drop or change an original rule, add an "ignore" or "change to" entry there instead of editing `SKILL.md` directly.

## Lint script

The skill includes a lint script that uses only the Python standard library. It flags Chinese clichés and exaggerated words for review and never rewrites text:

```bash
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint.py draft.md
python3 ~/.claude/skills/kevin-tone/scripts/tone_lint.py --self-test
```

The script only checks Chinese text and cannot verify facts; a full read-through is still the final check.

## License

[MIT](./LICENSE)
