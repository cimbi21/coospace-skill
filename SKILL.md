---
name: coospace-test-generator
description: Generate programming exam question sets (CooSpace tests) where students decide whether true/false statements about a code snippet are correct. Works for multiple languages (Python, Java, C, JavaScript, and any language Pygments supports). Use this skill whenever the user wants to create a programming quiz, test, exam, question bank, or CooSpace import for a coding topic — they will typically supply a topic name, a point score, and (when asked) how many example code snippets to produce. Triggers include phrases like "kérdéssor", "teszt", "CooSpace", "programozási kérdések", "make a coding quiz", or any request to turn code concepts into importable true/false code questions. The skill produces example source files for approval, then a YAML question bank for approval, then runs make_coospace_test.py to emit an importable .zip.
---

# CooSpace Test Generator

This skill produces **CooSpace-importable programming exams**. Each question shows the student a code snippet (rendered as a syntax-highlighted image, in any supported language) and a set of true/false statements about what happens when the code runs; the student must pick which statements are true. The skill follows a strict, approval-gated workflow so the human stays in control of the content before any zip is built.

## The output, in one picture

```
<topic>.zip                        ← import this into CooSpace
└── <topic>/<topic>_N.cgqn        ← one per generated question (-q controls how many)
    ├── Questions.xml             ← question text + statements + correct answer key
    └── Files/N/<question_id>.png ← the code snippet rendered as a syntax-highlighted image

<topic>_source.zip                 ← the editable originals (kept alongside)
├── <topic>.yaml                  ← the question bank
└── kod/<topic>/...               ← the code snippets it references
```

The student never sees raw text of the code — it's an image — and the statements are drawn randomly (mix of correct/incorrect) from the YAML bank, so every generated question is a different random subset.

## Calling the skill with flags (quick start)

The user can pass parameters as flags right in their request, so they don't have to be asked one by one. Parse any of these out of the invocation when present; ask only for what's missing.

| Flag | Aliases | Meaning | Values | Default |
|------|---------|---------|--------|---------|
| `--topic` | `--téma`, `-t` | topic name (CooSpace folder + YAML id) | free text | *(ask)* |
| `--difficulty` | `--diff`, `--nehézség` | exam difficulty | `easy`/`medium`/`hard` or `könnyű`/`közepes`/`nehéz` | `medium` |
| `--code-lang` | `--lang`, `--programnyelv` | programming language (syntax highlighting) | `python`, `java`, `c`, `javascript`, … | `python` |
| `--exam-lang` | `--nyelv`, `--kérdésnyelv` | natural language of the exam | `magyar`/`hu`, `angol`/`en`, … | `magyar` |
| `--snippets` | `-n`, `--kódok` | number of example snippets | integer | *(ask)* |
| `--score` | `--pont` | points per question | integer | *(ask)* |

**Example invocation:**
```
CooSpace teszt --topic="Python OOP" --difficulty=nehéz --code-lang=python --exam-lang=magyar --snippets=3 --score=6
```

Accept loose forms too: `--difficulty nehéz` (space instead of `=`), bare words ("nehéz Python teszt"), or English/Hungarian mixed. Restate what you parsed back to the user before generating so they can correct it. If `--snippets` or `--score` aren't given, still ask for them (don't invent a default).

## Inputs the skill needs from the user

These define a question set. Take them from flags if provided (see above); otherwise ask for anything missing:

1. **Téma neve / topic name** — e.g. "Python OOP", "Java öröklődés". This becomes the folder name in CooSpace and the YAML `topic`/`id`.
2. **Pontszám / score** — points per question (integer), e.g. `6`. This is the YAML `score`. (`--score`)
3. **Programnyelv / code language** — the programming language of the snippets (e.g. `python`, `java`, `c`, `javascript`). Any Pygments-supported language works; it controls syntax highlighting in the rendered image. Defaults to `python` if unstated. Set it once per topic in the YAML (`language:`), or per question if a topic mixes programming languages. (`--code-lang`)
4. **A kérdések nyelve / natural language of the exam** — the human language the exam is written in: Hungarian, English, etc. Default to Hungarian unless the user signals otherwise. This is a *different* axis from the programming language and it affects **two** things:
   - the wording of all `correct`/`incorrect` statements, and
   - **the text inside the code itself** — variable names, string literals, and comments. If the exam is in Hungarian, the code uses Hungarian identifiers/strings (`eredmeny1`, `"Buksi: Vau vau!"`); if in English, it uses English ones (`result1`, `"Rex: Woof woof!"`). Keep the code and the statements in the same natural language so the question reads as one coherent whole. (`--exam-lang`)
5. **Nehézség / difficulty** — `easy` / `medium` / `hard` (default `medium`). This is **primarily about the code's complexity** — harder = more steps, more interacting state, trickier logic — and the statements just follow the code faithfully (see `references/difficulty.md`):
   - *easy*: short, linear code, few moving parts; statements test direct, obvious outcomes.
   - *medium*: a couple of interacting pieces and one "trap"; predicting outcomes takes a step or two of tracing.
   - *hard*: a genuinely more complex snippet — more interacting state and subtle behavior (mutation vs. rebinding, capped counters, silent setter rejection, chained operations). The difficulty comes from the code, not from deceptive wording in the answers. (`--difficulty`)
6. **Példakódok száma / number of example snippets** — how many *distinct* code examples to write. **Ask the user this explicitly if not given via `--snippets`** — don't assume a default. Each snippet becomes one question entry in the YAML with its own correct/incorrect statement pool. Use `ask_user_input_v0` if available.

> **Two languages, don't conflate them.** "Programnyelv" = Python/Java/C → syntax highlighting (YAML `language` field). "A kérdések nyelve" = magyar/angol → the words in the statements *and* in the code (identifiers, strings, comments). A question can be Python code with English text, or Java code with Hungarian text — any combination.

Two more parameters are asked **later**, right before generation (not now): `-q` (how many questions to draw per topic) and `-a` (how many answer options per question).

## Question types — what's supported

The generator currently implements **`code`** and **`multiple`/`multi`** question types, and these are the ones to use. The YAML also accepts `single` and `truefalse`, but **these are not implemented in the generator** (they're `#TODO` stubs that produce empty questions). Do NOT use `single` or `truefalse` until the generator implements them, and never hand-write CooSpace XML for them by guessing the format — a wrong format silently produces broken imports. If a user specifically needs single-choice or a different format, tell them it's not yet supported by the generator and offer the `code`/`multiple` true-false-statement format instead, which is the skill's core strength.

---

## Workflow — follow these stages in order

This is an approval-gated pipeline. **Do not skip a gate.** After each generation step, stop and show the result, and wait for the user to approve or request changes before moving on.

### Stage 0 — Collect inputs

First, **parse any flags** from the invocation (`--topic`, `--difficulty`, `--code-lang`, `--exam-lang`, `--snippets`, `--score`; see the flag table above). Then confirm the topic name, score, programming language, exam natural language (magyar by default), and **difficulty** (medium by default). **Explicitly ask for anything still missing** — especially the topic, the number of snippets, and the score if no flag supplied them; don't invent those. Restate the resolved settings back to the user in one line before proceeding. Pick a short machine-safe `id`/folder slug from the topic name (lowercase, no spaces, e.g. `python_oop`, `java_oroklodes`).

### Stage 1 — Generate the example code snippets → **APPROVAL GATE**

Write one source file per requested snippet, in the chosen language. **Match the chosen difficulty** (see `references/difficulty.md`): easy snippets are short and linear; hard snippets have more interacting state and at least one subtle "trap." Each snippet must:

- Be **self-contained and runnable/compilable with no errors** (the first correct statement is always "A program futási hiba mentesen lefut").
- Illustrate the chosen topic with clear, exam-worthy behavior.
- Capture observable outcomes in clearly-named variables. **Name them in the exam's natural language**: Hungarian exam → `eredmeny1`, `eredmeny2`, …; English exam → `result1`, `result2`, …. Likewise write **string literals and comments in that same language** (Hungarian exam → `"Buksi: Vau vau!"`; English exam → `"Rex: Woof woof!"`). These variables are what the statements will reference, so keep the names consistent between code and statements.
- Use realistic but simple values so the statements have unambiguous truth values.

Use the right file extension for the language (`.py`, `.java`, `.c`, `.js`, …). See `references/code_guidelines.md` for detailed conventions and worked patterns, and `assets/examples/` for the canonical Python mintakódok.

**Verify each snippet actually runs** before showing it. For Python: `python3 01.py && echo OK`. For other languages, compile/run with the appropriate toolchain if available (`javac Foo.java`, `gcc foo.c`), or at minimum trace the execution carefully by hand and double-check the claimed values. The code must be genuinely correct — every statement's truth value depends on it.

Then present the snippets to the user for approval: *"Itt vannak a példakódok. Jók így, vagy módosítsak rajtuk?"* **Wait for approval.** Do not write the YAML until the code is approved.

### Stage 2 — Generate the YAML question bank → **APPROVAL GATE**

For each approved snippet, write one question entry. The YAML schema is in `references/yaml_schema.md`; study `assets/examples/szkript02.yaml` for the exact shape and tone.

Per question, derive the statement pools **directly from the code you just wrote**:

- `correct:` — true statements about the run. Always start with "A program futási hiba mentesen lefut", then the actual `eredmeny` values. Keep each statement **short and to the point** — state the fact, not a lecture.
- `incorrect:` — plausible but false statements: common misconceptions, off-by-one errors, "the setter throws an exception" when it silently returns, etc. Same brevity.

**Keep statements concise.** State each fact in a short clause — "Az eredmeny1 értéke 5 lesz", not "Az eredmeny1 értéke 5 lesz, mert a birthday() metódus minden hívásnál egyesével növeli az age attribútumot, és kétszer hívtuk meg." Prefer the bare value/behavior. A *few* short "why" clauses are fine for the genuinely non-obvious traps (e.g. "...mert 3 + 1 + 1 = 5"), but don't make most statements explanatory — they should read like quick true/false checks, not teaching notes.

**Difficulty lives in the code (Stage 1), not in wordy statements.** Keep the false statements fair — clearly wrong to a student who traced the code. Don't manufacture difficulty through near-identical wording traps. See `references/difficulty.md`.

Aim for **8–14 correct** and **6–10 incorrect** statements per question so the random sampler (`-a`) has room to vary. Write statements in the **exam's natural language** — the same one the code's identifiers and strings use (the mintában magyar).

Critical formatting rules (see `references/yaml_schema.md` for the full list):
- Wrap statements containing `<`, `>`, `<=`, `>=` carefully — the generator escapes these, but quote the whole string in YAML if it starts with a quote or contains a colon.
- Every question needs `type: code` and a `file:` path pointing to its snippet.

Then present the YAML for approval: *"Itt a kérdésbank. Nézd át az állításokat — jók, vagy igazítsak rajtuk?"* **Wait for approval.**

### Stage 3 — Ask for `-q` and `-a`, then generate the zip

Only now, ask the two generation parameters:

- **`-q` (kérdések száma):** how many questions to generate per topic. Each is an independent random draw — useful for giving each student a slightly different question. Default 1.
- **`-a` (válaszlehetőségek száma):** how many answer options per question (mix of correct + incorrect). Default 4.

Use `ask_user_input_v0` for this if it's available — two quick taps beat typing.

Then lay out the files in the structure the generator expects and run it (font setup is handled automatically — see below):

```bash
python3 scripts/make_coospace_test.py <yaml_path> -q <Q> -a <A>
```

This produces the importable `<topic>.zip`. **Then also bundle the source files** (the YAML + the referenced snippets) into a second zip, so the author keeps the editable originals:

```bash
python3 scripts/pack_sources.py <yaml_path>
```

This writes `<topic>_source.zip` (one per topic), mirroring the on-disk layout so it can be unzipped and re-run later.

### Stage 4 — Return both zips

Present **both** files with `present_files`, the importable CooSpace zip first:
1. `<topic>.zip` — import this into CooSpace.
2. `<topic>_source.zip` — the original YAML + code snippets, for editing or re-running later.

Briefly remind the user how to import the first one (see `references/import_guide.md` — the 3-dots → "Importálás zip-ből..." flow in CooSpace5), and note that the second zip is the editable source.

---

## Running the generator — environment setup

The generator renders each code snippet to a PNG using Pygments' `ImageFormatter`. Setup:

1. **Python packages:** `pillow`, `pygments`, `ruamel.yaml`
   ```bash
   pip install -r scripts/requirements.txt --break-system-packages -q
   ```

2. **A monospace font.** The generator tries `Consolas` first and **automatically falls back** to DejaVu Sans Mono, Liberation Mono, or another available monospace font, so it works out of the box on Linux without the old `FontNotFound: "Consolas"` error. If none of the candidates exist, install one:
   ```bash
   apt-get install -y fonts-dejavu fonts-liberation   # or equivalent
   ```
   Check what's available with `fc-list | grep -i mono`.

You can run the generator directly — no font-patching of the script is needed:

```bash
python3 scripts/make_coospace_test.py <yaml_path> -q <Q> -a <A>
```

### File layout the generator expects

The generator resolves each question's `file:` path **relative to the directory of the YAML file**. So if the YAML says `file: kod/<topic>/01.py`, place the snippets accordingly:

```
work/
├── <topic>.yaml
└── kod/<topic>/01.py, 02.py, ...   (or Foo.java, foo.c, etc.)
```

Run from `work/`. The script writes `<topic>.zip` into the current directory and cleans up its `temp/` scratch folder automatically. (The `--absolute` flag instead treats `file:` as an absolute/CWD-relative path — handy if you don't want the `kod/<topic>/` nesting.)

### Highlighting a line (optional)
If you want a specific code line emphasized in the rendered image, end that line with `//*` in the source file — the generator strips the marker and highlights the line. Use sparingly for "look here" hints.

---

## Quick reference: what each bundled file is for

- `scripts/make_coospace_test.py` — the generator. It picks the syntax highlighter from the YAML `language` field and auto-falls-back on fonts. Don't rewrite it; call it.
- `scripts/pack_sources.py` — bundles the YAML + referenced snippets into `<topic>_source.zip` (the editable originals). Run after the generator.
- `scripts/requirements.txt` — Python dependencies.
- `references/code_guidelines.md` — how to write good exam snippets.
- `references/difficulty.md` — what easy/medium/hard mean for the code and the statements.
- `references/yaml_schema.md` — exact YAML structure, language field, escaping rules, statement-count guidance.
- `references/import_guide.md` — how the user imports the zip into CooSpace5.
- `assets/examples/` — the canonical Python mintakódok (`01.py`–`03.py`) + `szkript02.yaml`, plus a Java example (`Account.java` + `java_minta.yaml`) showing the `language:` field. **Read these first** when in doubt about style.

## Style reminders

- Keep statements unambiguous: each must be clearly true or clearly false given the code. Avoid statements whose truth depends on interpretation.
- Write the exam in the natural language the user chose (magyar in the mintában) — and write it **everywhere**: in the statements *and* in the code's variable names, string literals, and comments. Don't mix natural languages within a question set (e.g. Hungarian statements over English-named variables reads badly). This natural-language axis is fully separate from the programming `language` field, which only sets syntax highlighting.
- Keep statements concise — short true/false checks, not teaching notes. A brief "why" clause is fine for a genuinely non-obvious trap, but most statements should just state the value or behavior.
- Never invent CooSpace behavior; if unsure how an import works, point to `references/import_guide.md`.
