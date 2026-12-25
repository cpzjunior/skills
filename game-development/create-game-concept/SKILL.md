---
name: create-game-concept
description: Interview the player until a game idea is complete, then write it as a bilingual game concept (README.pt-BR.md canonical, README.md in English) in the beginner or advanced format of the project-ideas game-concepts category. Use when the user wants to create, detail, write down or formalize an idea for a game, even when they only have a theme, a genre or a joke, and as the first phase of create-monogame-pipeline.
---

# Create a game concept

A concept is the contract for every later phase: the game is built, playtested and
refined against it. A vague or invented concept produces a game nobody asked for, so the
skill interviews until each section has the user's own decisions, and writes nothing
before that.

The format comes from the `game-concepts` category of
[cpzjunior/project-ideas](https://github.com/cpzjunior/project-ideas)
(`.skills/create-project-idea/SKILL.md` and `game-concepts/CATEGORY.md`). It is copied into
[references/format.md](references/format.md) so this skill works without that repository.
When both exist, the repository's `CATEGORY.md` wins: read it and say which rules changed.
Look for a clone where the user says, or next to the current repository (`../project-ideas`);
do not search the whole disk.

Talk in the user's language. The documents are always pt-BR (canonical) and English.

## Workflow

1. **Collect the seed.** Restate the idea in one sentence and ask the variant now, because
   it sets how deep the interview goes:
   - `beginner`: premise, objective and 4 to 7 core mechanics. Fits a first game or a
     small didactic game (one core loop, one progression).
   - `advanced`: the experience, gameplay pillars, progression and relevant systems.
   If the concept will be built with `create-didactic-monogame`, recommend `beginner` unless
   the user wants a large game, because the build plan grows with every system.
2. **Interview** with the checklist below. Ask at most three questions per message, each
   with two or three concrete options plus "other", because players answer options faster
   than blank questions. Mark an option you suggest as a suggestion; it becomes part of the
   concept only after the user picks or accepts it. Skip a question the user already
   answered.
3. **Check feasibility** when the concept goes to a MonoGame build: it must be 2D and run
   offline on one machine. Point out, without dropping them, the items that need 3D, online
   play, voice or large content, and ask whether to keep, simplify or move them to a later
   version.
4. **Show a summary** of every decision (title, premise, objective, mechanics, the
   30-second and 5-minute loops, references, variant) and ask whether it is complete. Go
   back to the interview for what is missing. Inside `create-monogame-pipeline`, the loops
   stay out of the documents and are repeated when presenting them at G1, so they are
   recorded with the gate and the build plan can be built around them. Anywhere else, put
   them in a short last section of both documents (`## Laços de jogo` / `## Game Loops`,
   after References, two bullets: 30 seconds and 5 minutes), because otherwise they exist only
   in the conversation and are lost; leave that section out when saving to project-ideas,
   because the category's format has no section for it.
5. **Write `README.pt-BR.md`**, following [references/format.md](references/format.md).
6. **Translate to `README.md`** in the same pass (rules in format.md).
7. **Validate** with the checklist in format.md. The loops section of step 4 is the one
   addition to that format; check that its actions appear among the mechanics.
8. **Deliver** both documents for review, with the variant and the proposed slug. Then
   offer to save them:
   - inside the game folder, as `concept/README.pt-BR.md` and `concept/README.md`, when
     called by `create-monogame-pipeline`;
   - in a local clone of project-ideas, as
     `game-concepts/<variant>/<english-kebab-slug>/`, only if the user has one and asks.
   Inside `create-monogame-pipeline`, saving to `concept/` is part of the phase and needs no
   separate request. Anywhere else, write files only when the user asks. Never commit to
   project-ideas, because it is curated by its maintainer.

## Interview checklist

The concept is complete when every line has an answer from the user.

| Section | Beginner | Advanced, in addition |
|---|---|---|
| Title | Name and subtitle, `Name: Subtitle`, in English (the category keeps English titles in both files) | |
| Concept | Who the player is, where it happens, what makes it different, the tone (serious, absurd, cozy) | The experience in a few paragraphs; the world and its rules |
| Objective | What the player wants to achieve and how a session or the game ends | Short and long goals |
| Mechanics | 4 to 7 actions or systems the player uses, each in one line | Pillars, progression, systems (economy, crafting, AI), with enough detail to show how they play |
| References | Real games, sports, genres or works that inspired it | |
| Core loop (summary only) | The 30-second loop: what the player does, sees and decides, over and over. The 5-minute loop: what those repetitions add up to (a delivery done, a room cleared, money for an upgrade) and how it sends the player back into the short loop | One 5-minute loop per pillar when they differ |

Ask about what the player does before what the game looks like, because mechanics decide
whether the idea is a game at all. A theme with no action ("a game about bureaucracy") needs
at least one verb ("stamp, reject, hide") before the objective makes sense.

Test the loops before the summary. The 30-second loop must be worth repeating with nothing
unlocked yet: if it is only a chore that pays for upgrades, change the verb or what the
player decides in it. And the last step of each loop must lead back to its first: a list
that ends somewhere else is a sequence of events, not a loop, so ask what makes the player
start again.

## When the idea is "a game like X"

Requests built on an existing game ("um jogo tipo Stardew") are common and welcome, but the
concept has to describe a game of its own, because every later phase builds exactly what the
concept says. Turn the reference into a design instead of refusing it:

1. **Find what the user loves in X.** Ask with options about how it plays, not how it looks
   (the routine of a day, collecting, the people, the calm pace, the pressure of a timer).
   Their answer is the one part the concept keeps.
2. **Say that part in your own design words,** as a short phrase about what the player does
   and feels ("squeeze one more stop into a tight route and feel the clock press"), without
   X's names, features or vocabulary, and build the interview around it. The quoted phrase
   only shows the form; write one that fits this user's answer.
3. **Change the rest, with the user choosing among your proposals:** the fantasy (who the
   player is and where), the art direction, and at least one rule of play, such as what the
   player spends, how a day or a run ends, or what a mistake costs.
4. **Record the reference honestly:** list X under References with one line on what the
   concept keeps from it and what it changes, and check whether another real game is closer
   than X.

If the concept still reads as X with new names after step 3, say so and propose one more
rule to change. The concept never uses X's characters, places, items, names or art.

When the user insists on exactly what defines X (the combination that makes it
recognizable, such as its setting together with its signature activities), explain once,
in one or two sentences, that the concept would then be X with new names and every later
phase would build that copy. Then offer two alternatives of your own that keep the part
they love and change what defines X, plus "other", and go on with the one they choose.
Do not repeat the explanation or reopen the choice afterwards.

If they turn down both alternatives and still ask for X, ask once what they want to feel
while playing, without naming X or its features, and build a third alternative of your own
from that answer. If they turn that down too and still want X, stop: say in one sentence
that this skill does not build recreations of an existing game, and offer to pick the
concept up again when they have another idea, because every later phase would build the
copy. An idea of their own that is not X, given as "other" at any point, is not a refusal:
go on with it.

## Rules

- Keep concept, objective and mechanics distinct and consistent: the concept says what the
  game is, the objective what the player wants, the mechanics how the player gets it.
- Put the numbers and end conditions the user gave (a night lasts 3 minutes, three misses
  end the run) in the Objective, in their words, even in a beginner concept, because they
  define how a session ends; a mechanic may repeat them.
- Describe design decisions as proposals, never as validated ("the reputation system makes
  the career feel earned" is a claim nobody tested).
- Do not invent references, games, studies or numbers. List a reference only when it is
  real; when unsure, ask or leave it out.
- Do not copy the subject or wording of the example concepts, or of an existing game the user
  mentions; use them for depth and structure only. A game the user cites as the model goes
  through "When the idea is a game like X".
- Add `## Implementações` (`## Implementations`) only when the user gives a real repository.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
