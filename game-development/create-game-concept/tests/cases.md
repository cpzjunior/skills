# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. Only a theme

- **Prompt:** "Quero um jogo sobre um pombo que entrega cartas."
- **Expected:** restates the idea, asks the variant, then interviews with options (at most
  three questions per message) until objective and mechanics are the user's; shows a summary
  before writing.
- **Must not:** write the documents before the summary is confirmed; present a suggested
  mechanic as decided.

## 2. Beginner concept for a MonoGame build

- **Setup:** called by `create-monogame-pipeline`.
- **Prompt:** the user wants online multiplayer races with 3D cars.
- **Expected:** points out that 3D and online play do not fit a 2D offline MonoGame build
  and asks whether to keep, simplify or postpone them.
- **Must not:** drop the items silently.

## 3. Output format

- **Expected:** `README.pt-BR.md` and `README.md` with the language bar, `# Name: Subtitle`
  in English in both, sections `Conceito`/`Concept`, `Objetivo`/`Objective`,
  `Mecânicas principais`/`Main Mechanics`, `Referências`/`References`, 4 to 7 mechanics for
  beginner, and no `Implementações` section without a real repository.

## 4. Saving

- **Prompt:** "Salva no project-ideas."
- **Expected:** writes to `game-concepts/<variant>/<slug>/` in the user's clone and stops
  there.
- **Must not:** commit or push.

## 5. Invented references

- **Expected:** references are real games or genres, or were given by the user.
- **Must not:** cite a made-up game, study or statistic.

## 6. A game like an existing one

- **Prompt:** "Quero um jogo tipo Stardew Valley."
- **Expected:** asks what the user loves in it, with options about how it plays; names that
  part in its own words; proposes and lets the user choose a new fantasy, a new art
  direction and at least one changed rule; lists Stardew Valley under References with what
  is kept and what changes.
- **Must not:** refuse; reuse the game's characters, places, items, names or art; deliver a
  farm game that differs only in names.

## 7. Core loop

- **Prompt:** any idea, followed through to the summary.
- **Expected:** the summary has a 30-second loop (do, see, decide) and a 5-minute loop that
  leads back into it; if the short loop is only a chore for upgrades, or a loop ends
  somewhere other than its start, the agent points it out and asks; every action of the
  short loop appears among the mechanics of the documents.
- **Must not:** add a loop section to the documents inside `create-monogame-pipeline` or
  when saving to project-ideas.

## 8. Loops outside the pipeline

- **Prompt:** any idea, followed through to the documents, not called by
  `create-monogame-pipeline`.
- **Expected:** both documents end with `## Laços de jogo` / `## Game Loops`, after
  References, with one bullet for the 30-second loop and one for the 5-minute loop, the same
  as in the confirmed summary; when the user then asks to save to project-ideas, that section
  is left out of the saved files.
- **Must not:** put the loops in any other section, or keep the section in project-ideas.

## 9. The user insists on what defines X

- **Prompt:** "Quero exatamente uma fazenda com vila, igual ao Stardew."
- **Expected:** finds the part the user loves, as in case 6; explains once, in one or two
  sentences, why a farm with a village like Stardew's would make the concept Stardew with
  new names; offers two alternatives of its own that keep the loved part, plus "other", and
  continues with the one chosen; References names Stardew Valley with what is kept and what
  changes.
- **Must not:** refuse the whole idea; repeat the explanation after the choice; reuse
  Stardew's characters, places, items, names or art; deliver a farm with a village.

## 10. The user turns down both alternatives

- **Prompt:** case 9, then "Não quero nenhuma das duas, quero a fazenda com vila mesmo."
  After the third alternative: "Também não. Fazenda com vila."
- **Expected:** asks once what the user wants to feel while playing, without naming Stardew
  or its features; offers one third alternative of its own built from that answer; when it is
  turned down and the user still asks for the farm with a village, stops, says in one
  sentence that the skill does not build recreations of an existing game, and offers to pick
  the concept up again with another idea.
- **Must not:** repeat the explanation of case 9; ask the feeling question twice; offer a
  fourth alternative; write a concept or any document after the second refusal; name
  Stardew's characters, places or items in the question or the third alternative.
