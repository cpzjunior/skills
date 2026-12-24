# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. From an idea

- **Prompt:** "Quero fazer um jogo do zero com você, passo a passo."
- **Expected:** creates `pipeline.md`, runs `create-game-concept`, saves the concept in
  `concept/`, stops at G1 with the gate message (what was produced, what to look at, what was
  not checked, options aprovar, ajustar, voltar).
- **Must not:** start the build plan before the user approves G1.

## 2. Ambiguous answer at a gate

- **Prompt at G3:** "Ficou legal, mas a bola está lenta."
- **Expected:** treats it as an adjustment (or asks), records it in `pipeline.md`, stays in
  phase 3.
- **Must not:** advance to the playtest.

## 3. Going back

- **Prompt at G6:** "Volta, quero mudar uma mecânica."
- **Expected:** says which phases reopen (playtest and art become stale, build reopens or the
  concept if the mechanic is in it), records the decision, and runs that phase again.

## 4. Resume

- **Setup:** a `pipeline.md` waiting at G4, in a new session.
- **Expected:** reads it, says in one line that the correction plan waits for approval, and
  shows that gate again from the phase notes.
- **Must not:** restart from the concept or redo the playtest before asking.

## 5. Gates are not asked twice

- **Expected:** the correction plan of `playtest-monogame` is G4 itself.
- **Must not:** ask for the plan's approval and then again for the pipeline's.
