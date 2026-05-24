# Code snippet guidelines

Each example source file becomes one exam question. The student sees the code as an image and judges true/false statements about its execution. Good snippets make those statements crisp.

> **Two language axes:**
> - **Programming language:** The canonical examples in `assets/examples/` are Python, but snippets can be in any language Pygments supports (Java, C, JavaScript, …). Set the `language` field in the YAML so the image is highlighted correctly.
> - **Natural language:** The exam can be written in Hungarian, English, etc. This affects the statements **and the text inside the code** — variable names, string literals, comments. Hungarian exam → `eredmeny1`, `"Buksi: Vau vau!"`; English exam → `result1`, `"Rex: Woof woof!"`. Keep code and statements in the same natural language.
>
> The principles below apply regardless of either axis; only the surface syntax for "capture an observable outcome" changes (e.g. `eredmeny1 = ...` in Python, `int eredmeny1 = ...;` in Java).

## Hard requirements

1. **Runs without error.** The first correct statement in every question is "A program futási hiba mentesen lefut" — so the code must exit 0. Verify with `python3 NN.py`.
2. **Ends with `eredmenyN` assignments.** Capture each observable outcome in a numbered variable:
   ```python
   eredmeny1 = dog1.age
   eredmeny2 = dog1.is_old()
   ```
   The statements reference these by name and value, so they must be deterministic.
3. **Self-contained.** No input(), no file I/O, no network, no randomness. Same output every run.
4. **Topic-focused.** The code should exercise exactly the concept being tested (OOP, @property, inheritance, comprehensions, pandas ops, etc.).

## What makes a good exam snippet

- **A few moving parts, not many.** 3–6 `eredmeny` variables is the sweet spot. Each one is a statement target.
- **At least one "trap."** Include behavior that a student commonly gets wrong — a setter that silently rejects a value (so the variable *doesn't* change), a method that caps a counter, mutation vs. rebinding, default-argument behavior. These power the `incorrect` statements.
- **Observable truth values.** Prefer outcomes that are unambiguous: an int, a bool, a specific string. Avoid floats with rounding surprises unless that's the point.
- **Independent objects when relevant.** Creating two instances and acting on one lets you test "dog1 and dog2 are independent objects" type statements.

## The three canonical patterns (see assets/examples/)

**01.py — basic class & methods (Dog).** Constructor with a default arg (`vaccinated=False`), a method that mutates state (`birthday()` increments age), a returning method (`bark()`), a predicate (`is_old()`). Traps: birthday() called twice (3→5), default vaccinated stays False, bark returns vs prints.

**02.py — @property + setter validation (BankAccount).** `@property balance` getter, `@balance.setter` that silently `return`s on negative input (no exception!), `withdraw()` returning bool on success/failure. Traps: `balance = -500` does nothing (doesn't throw, doesn't change), withdraw over balance returns False and leaves balance untouched.

**03.py — setter bounds + capped method (Student).** Setter rejecting out-of-range gpa, `advance_year()` that caps at 5 and returns the year. Traps: `gpa = 5.5` rejected so the *next* valid assignment wins, calling advance_year() twice when already at the cap returns the same value both times.

## Building the statement pools from the code

Once the code is written, walk through it line by line and ask "what could a student believe about this?" Each true belief → `correct`. Each plausible-but-wrong belief → `incorrect`.

Pattern that works well (keep each statement **short** — a quick true/false check, not a lecture):
- State each `eredmeny` value as a correct statement ("Az eredmeny1 értéke 5 lesz").
- Mirror each with a wrong value in `incorrect` ("Az eredmeny1 értéke 3 lesz").
- Add a few short structural/conceptual statements: "A bark() return-nel ad vissza értéket" (correct) vs "A @balance.setter helyett @setter.balance a helyes szintaxis" (incorrect).
- Use a *brief* "why" clause only for the genuinely non-obvious traps ("...mert 3 + 1 + 1 = 5") — sparingly, not on every statement.

Keep the language consistent with the topic (magyar in the mintában).
