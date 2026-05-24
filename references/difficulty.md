# Difficulty levels

Difficulty is set per run (flag `--difficulty`, default `medium`). Accept `easy`/`medium`/`hard` and the Hungarian `könnyű`/`közepes`/`nehéz`. Use the same level consistently across all snippets in one request unless the user asks to vary it.

**Difficulty is primarily about the code, not the statements.** A harder level means a more complex snippet — more steps, more interacting state, trickier logic and edge behavior — that demands more careful tracing to predict the outcomes. The statements simply describe that code faithfully and **stay concise** (state the fact, not a paragraph); the difficulty does **not** come from deliberately deceptive distractors or wordy explanations. Keep the false statements fair: clearly false to a student who actually traced the (harder) code. The challenge should be "did you understand what this code does," not "did you spot the wording trick" or "did you read the long sentence."

The goal at every level is the same: each statement must have an unambiguous truth value given the code.

## easy / könnyű

**Code:** Short and linear. One small class or a few statements. 2–4 observable outcomes. No surprising behavior — what you read is what happens. Avoid mutation-vs-rebinding subtleties, capped counters, silent rejections.

**Statements:** direct readouts of the outcomes ("eredmeny1 értéke 5 lesz") and one or two simple structural facts ("a bark() return-nel ad vissza értéket"). False statements are clearly wrong values or obvious misconceptions. Light on "why" statements; the outcomes are self-evident.

**Example shape:** a class with a getter and one mutating method, called once or twice.

## medium / közepes (default)

**Code:** A couple of interacting pieces and **one trap**. E.g. a method called twice (3→4→5), a default argument that stays unchanged, two independent objects. ~3–5 outcomes — predicting them takes a step or two of tracing.

**Statements:** outcomes plus "why" statements that explain the non-obvious one ("...mert 3 + 1 + 1 = 5"). False statements mirror each true outcome with a wrong value or wrong reasoning, plus one conceptual distractor ("a self paramétert manuálisan kell megadni") — still fair, not tricky wording.

**Example shape:** the canonical `01.py` Dog (birthday twice, default vaccinated) — this is the medium baseline.

## hard / nehéz

**Code:** This is where the difficulty lives. Write a genuinely more complex snippet: **more steps and more interacting state**, plus **subtle behavior** the student must reason through — silent setter rejection (value doesn't change, no exception), a counter capped at a max (`advance_year()` returning the same value on the second call), mutation of a shared/contained list, `@property` with validation, conditional returns, loops or comprehensions that accumulate state, several method calls whose order matters. 4–6 outcomes, several of them depending on the tricky logic. The student has to trace carefully to get them right — that's the point.

**Statements:** state the outcomes concisely, with a *few* short "why" clauses only for the genuinely subtle mechanics ("...mert 5.5 > 5.0, a setter nem módosít"). Keep them brief — not paragraphs. False statements stay fair — wrong value or wrong reasoning that a student who correctly traced the code rejects. Don't manufacture difficulty through near-identical wording traps; the hard code already supplies the challenge.

**Example shape:** lean on the canonical `02.py` (BankAccount, silent negative-balance rejection) and `03.py` (Student, gpa bounds + capped advance_year), and go a bit further — chain more operations or add a second interacting object.

## Quick mapping

The first column is the lever; the rest follow from it.

| | **code complexity (primary)** | trap(s) | "why" statements | false statements |
|---|---|---|---|---|
| easy | linear, 2–4 outcomes | none | few | obviously wrong, fair |
| medium | 1 interaction + 1 trap | 1 | some | wrong value/reason, fair |
| hard | multiple interactions, subtle logic | 2+ subtle | many | wrong value/reason, fair (no wording tricks) |

Whatever the level, still aim for **8–14 correct** and **6–10 incorrect** statements so the random sampler has variety to draw from.
