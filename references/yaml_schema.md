# YAML question-bank schema

The generator reads one YAML file describing topics and their questions. Study `assets/examples/szkript02.yaml` alongside this.

## Structure

```yaml
topics:
  - topic: <human-readable topic name; becomes the CooSpace folder name>
    id: <machine id / slug for the topic>
    score: <integer points per question>
    language: <optional: python | java | c | javascript | ... ; default python>
    questions:
      - question: <the prompt shown above the code image>
        id: <unique id for this question, e.g. OOP_DOG; used as the PNG filename>
        type: code
        file: <path to the source snippet, relative to the YAML's directory>
        language: <optional per-question override of the topic language>
        correct:
          - <a true statement about the program's behavior>
          - ...
        incorrect:
          - <a plausible but false statement>
          - ...
```

One YAML can hold multiple `topics`, and each topic multiple `questions`. Each topic → one CooSpace folder. Each question entry → one pool the generator draws from.

## Language and syntax highlighting

The `language` field controls which Pygments lexer renders the code image. Set it at the topic level (most common — all snippets in one language), or override per question if a topic mixes languages. Any Pygments-supported name works: `python`, `java`, `c`, `cpp`, `javascript`, `csharp`, `go`, `rust`, etc. If omitted or unknown, it defaults to `python`. The file extension of the snippet (`.py`, `.java`, …) is up to you — the lexer choice comes from `language`, not the extension.

## Field rules

- **`type`** must be `code` for code-image questions. (`multiple`/`multi` also work — same true/false-statement mechanics, but without a code image.) The generator has stubs for `single` and `truefalse` but they are **not implemented** (`#TODO`, they produce empty questions) — **do not use them**. Stick to `code`.
- **`file`** is required for `code`. By default it's resolved relative to the directory containing the YAML file. With the generator's `--absolute` flag it's taken as-is from the current working directory instead.
- **`id`** must be unique within the topic; it's used to name the rendered PNG (`<id>.png`). If you have several similar questions, suffix with numbers.
- **`question`** is the same for every code question in the mintában: "Az alábbi kód alapján döntsd el az állításokról, hogy igazak vagy hamisak (a program futása után)!" — reuse it unless the user wants different phrasing.

## How sampling works (why pool sizes matter)

At generation time the script picks, per question:
- A random number of correct answers between roughly `(a - len(incorrect))` and `min(a, len(correct))`.
- Fills the rest of the `-a` slots with random incorrect answers.
- Shuffles them (RandomOrder).

So with `-a 4` and pools of ~12 correct / ~8 incorrect, each generated question is a fresh 4-statement mix. **Provide generous pools** — aim for **8–14 correct** and **6–10 incorrect** per question — or the randomness collapses and every student sees nearly the same thing. Too few incorrect statements relative to `-a` forces more corrects in; the script handles it but variety suffers.

## Escaping and quoting

The generator escapes `<`, `>`, `<=`, `>=` into HTML entities for the rendered options, so you can write them naturally in statements (e.g. "5 nem nagyobb 8-nál", "3000 <= 12000"). But YAML itself still has rules:

- **Quote any statement that contains a colon `:`** or that starts with a quote/special char. Example:
  ```yaml
  - 'Az eredmeny5 értéke "Buksi: Vau vau!" lesz'
  ```
- Use single quotes to wrap statements that themselves contain double quotes.
- Keep each statement on one line.

## Writing good statements

- **Always include** "A program futási hiba mentesen lefut" as the first correct statement.
- State each `eredmeny` value explicitly as a separate correct statement.
- Add *why* statements that explain the value — these teach the concept.
- For `incorrect`, target real misconceptions: wrong arithmetic, "the setter throws an exception", "the method returns None", "self must be passed manually", "default value must always be supplied". A good wrong answer is one a half-prepared student would believe.
- Match the language of the code/topic. Don't mix languages within a set.

See `szkript02.yaml` for ~12 correct / ~8 incorrect per question done well.
