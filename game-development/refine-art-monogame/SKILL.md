---
name: refine-art-monogame
description: Refine the art of a MonoGame (C#/.NET) 2D game so it looks designed instead of AI-generated - audit sprites, palette, UI and fonts from captures, propose a plan of what to change and why, wait for the user's approval, redraw the sprites with design-2d-sprites and apply everything in the game (Content Pipeline, SpriteFonts, point sampling, integer scale), with before and after captures. Use when the user says the game looks generic, placeholder, programmer art or "AI slop", wants better art or visual polish in a MonoGame game, and as a phase of create-monogame-pipeline.
---

# Refine the art of a MonoGame game

Games an agent builds look alike: primitive shapes in framework default colors, one font
stretched to every size, blurred scaling, gradients and glows for depth, everything centered.
None of it is wrong code, so tests pass; it reads as unfinished. This skill finds those
signs in the game's own captures, agrees a direction with the user and changes the art
without changing how the game plays.

Talk in the user's language. Never redraw or apply before the plan is approved, because art
direction is the user's taste, not a fact the agent can check.

## Workflow

1. **Capture the before.** Use the playtest scenarios of `playtest-monogame` when the game
   has them (they repeat exactly); otherwise add the harness from that skill or ask the user
   for F2 captures. Cover every scene: menus, options, each stage type, a busy moment, win
   and loss, the longest language. Copy them to `art/before/`.
2. **Audit.** Run `python scripts/art_audit.py audit art/before src/<Game>/Content`, and
   again with `--crop X,Y,W,H` on an area of the world without UI text, because a smooth UI
   font dominates the numbers of a full capture. Read [references/slop.md](references/slop.md). Look at each capture yourself and note every
   sign, with the capture that shows it. The script counts what can be counted (colors, soft
   edges, default colors, neon share, partial alpha, pixel blocks); the eye judges
   composition, hierarchy, consistency and whether the art fits the concept's tone.
3. **Propose the plan** in the format below and stop. Wait for the user's explicit approval;
   a comment on one item changes the plan, not the approval. Inside
   `create-monogame-pipeline`, this is the art gate.
4. **Redraw the sprites** with `design-2d-sprites`, following its workflow: it infers size and
   frames from the game, which this skill passes on (virtual resolution, cell or collider
   sizes, mechanics, background color, the approved palette). The approved plan is that
   skill's confirmation of size, frames and style; do not ask again. Write the approved
   palette once as the game palette file (`art/palette.json`, as that skill's
   `references/cast.md` describes) and point every sprite at it, and reuse it in the UI.
   Give each sprite its role, line up all the base frames with `sprites.py lineup` before
   animating them, fix what the lineup shows, and put the lineup in the report.
5. **Apply in the game** with [references/monogame-art.md](references/monogame-art.md):
   textures and fonts through the Content Pipeline, point sampling, integer scale, the same
   palette in themes and UI. Keep colliders, speeds and timings in `Core/` as they are; art
   follows the rules, never the other way round.
6. **Verify.** `dotnet build`, `dotnet test` and every playtest scenario must pass as before,
   because a sprite with a new size must not change a hitbox. Capture the after with the same
   scenarios into `art/after/` and run
   `python scripts/art_audit.py compare art/before art/after --out art/compare`, then audit
   `art/after` again, with the same crop. Capture one scenario with `"window": [1920, 1080]`
   (playtest harness) to show the scaling the plan chose.
7. **Report**: the side-by-side images of the main scenes, each plan item done or not and
   why, the audit numbers before and after, what still looks off, and what needs the user's
   eyes on a real screen (colors on their monitor, readability at their window size).
8. Propose lessons learned (see the end).

## Plan

Open with the direction in three lines, with two options when the concept allows more than
one: palette (number of colors and the ramps, e.g. 16 colors in 5 ramps, with a swatch
image), pixel scale (sprite size and the integer scale it is drawn at) and font (a pixel or
display font under an open license, at which sizes). Then a table, one row per change:

| # | What looks off | Evidence | Change | Why | Cost |
|---|---|---|---|---|---|
| A1 | Paddles are flat `Color.Red` rectangles | `before/match-0300.png` | 24x96 sprite with 3-tone ramp and edge light | Shape and material tell the player what it is and where it faces | 1 sprite, 2 frames |

Group rows by sprites, palette, UI, fonts, effects and background. Mark what changes how the
game plays or reads (a bigger sprite that hides the ball, a darker background that hides a
hazard) as a design decision, apart, with options and the default that applies if the user
approves without picking. End with what you suggest leaving as is.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
