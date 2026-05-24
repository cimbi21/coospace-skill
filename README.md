# CooSpace Test Generator

This is a Claude skill that create a **CooSpace-importable zip**. Each question shows the student a code snippet — rendered as a syntax-highlighted image — together with a set of statements about what the code does when it runs. The student decides which statements are true. The skill produces a ready-to-import `.zip` for CooSpace plus a second `.zip` with the editable source files.

## What you get

Two zip files per topic:

- **`<topic>.zip`** — import this into CooSpace. It contains one `.cgqn` package per generated question, each with a `Questions.xml` (the prompt, the answer options, and the correct-answer key) and a PNG of the code snippet.
- **`<topic>_source.zip`** — the editable originals: the question-bank YAML and the code snippets it references, in their on-disk layout, so you can tweak and regenerate later.

Because the code is shown as an image and the statements are drawn randomly from a larger pool, each generated question instance is a different subset — useful for giving students slightly different versions.

## How it works (workflow)

The skill is **approval-gated** — it stops for your sign-off before moving on, so you stay in control of the content:

1. **Collect inputs** — topic, score, programming language, exam language, difficulty, and how many example snippets. These can be passed as flags or filled in by asking.
2. **Generate the code snippets → you approve.** One runnable source file per snippet, each ending in observable result variables.
3. **Generate the YAML question bank → you approve.** For each snippet, a pool of true and false statements about its behavior.
4. **Ask for `-q` and `-a`, then build.** `-q` = how many question instances to generate; `-a` = how many answer options each shows. The skill runs the generator and the source packer.
5. **Return both zips** — the CooSpace import zip and the source zip.

## Calling it with flags

You can pass parameters directly in your request so the skill doesn't have to ask one by one:

| Flag | Aliases | Meaning | Default |
|------|---------|---------|---------|
| `--topic` | `--téma`, `-t` | topic name (becomes the CooSpace folder + YAML id) | *(asked)* |
| `--difficulty` | `--diff`, `--nehézség` | `easy` / `medium` / `hard` (or `könnyű`/`közepes`/`nehéz`) | `medium` |
| `--code-lang` | `--lang`, `--programnyelv` | programming language for syntax highlighting | `python` |
| `--exam-lang` | `--nyelv`, `--kérdésnyelv` | natural language of the exam | `magyar` |
| `--snippets` | `-n`, `--kódok` | number of example code snippets | *(asked)* |
| `--score` | `--pont` | points per question | *(asked)* |

Example:

```
CooSpace test --topic="Python OOP" --difficulty=hard --code-lang=python --exam-lang=english --snippets=3 --score=6
```

Loose forms work too — a space instead of `=`, bare words, or mixed Hungarian/English. The skill restates what it parsed before generating so you can correct it.

## Two independent "language" settings

These are easy to confuse, so the skill keeps them separate:

- **Programming language** (`--code-lang`): controls syntax highlighting of the rendered code image. Any language Pygments supports — Python, Java, C, JavaScript, and more.
- **Natural language of the exam** (`--exam-lang`): the human language everything is written in. It affects both the statements **and the text inside the code** — variable names, string literals, comments. A Hungarian exam uses Hungarian identifiers (`eredmeny1`, `"Buksi: Vau vau!"`); an English exam uses English ones (`result1`, `"Rex: Woof woof!"`).

Any combination is fine — e.g. Java code with Hungarian text, or Python code with English text.

## Difficulty

Difficulty is **primarily about the code**, not about tricky wording in the answers:

- **easy** — short, linear code; statements check direct, obvious outcomes.
- **medium** — a couple of interacting pieces and one "trap"; predicting outcomes takes a step or two of tracing.
- **hard** — genuinely more complex code: more interacting state and subtle behavior (mutation vs. rebinding, capped counters, silent rejections, chained operations). The challenge is understanding what the code does.

Statements stay **concise** at every level — short true/false checks rather than long explanations.

## Question types

Use the **`code`** type (the skill's focus): a code image with true/false statements. The plain **`multiple`/`multi`** type works too (same mechanics, no image). The generator's `single` and `truefalse` types are unimplemented stubs and should not be used.

## Package layout

```
coospace-test-generator/
├── SKILL.md                       # the skill instructions Claude follows
├── scripts/
│   ├── make_coospace_test.py      # the generator: YAML → importable CooSpace zip
│   ├── pack_sources.py            # bundles YAML + snippets into <topic>_source.zip
│   └── requirements.txt           # pillow, pygments, ruamel.yaml
├── references/
│   ├── code_guidelines.md         # how to write good exam snippets
│   ├── difficulty.md              # what easy/medium/hard mean
│   ├── yaml_schema.md             # YAML structure, language field, escaping rules
│   └── import_guide.md            # how to import the zip into CooSpace5
└── assets/examples/
    ├── 01.py, 02.py, 03.py        # canonical Python sample snippets
    ├── szkript02.yaml             # matching sample question bank
    ├── Account.java               # Java sample snippet
    └── java_minta.yaml            # sample showing the language: field
```

## Requirements

The generator renders code to images with Pygments, which needs:

```
pip install -r scripts/requirements.txt --break-system-packages
```

It also needs a monospace font. The generator tries Consolas first and automatically falls back to common Linux fonts (DejaVu Sans Mono, Liberation Mono, …), so it works out of the box on most systems. If none are present, install one (e.g. `fonts-dejavu`).

## Running the generator directly

The skill normally drives these, but you can run them by hand:

```
# Build the importable CooSpace zip
python3 scripts/make_coospace_test.py <yaml_path> -q <num_questions> -a <num_answers>

# Bundle the source files
python3 scripts/pack_sources.py <yaml_path>
```

Snippet paths in the YAML (`file:`) are resolved relative to the YAML's own directory, so keep the YAML and its `kod/<topic>/` folder together.

## Importing into CooSpace5

1. Create a folder in your scene (or an existing one) and set permissions so students can't see the questions.
2. Open the folder, click the three dots (⋮) in the top-right.
3. Choose **"Importálás zip-ből..."** (Import from zip) and select `<topic>.zip`.
4. The questions upload into a folder named after the topic.

See `references/import_guide.md` for details.
