---
name: game-development
description: Router and shared principles for building games with coding agents. Use for any game development task (new game, mechanics, physics, CPU opponents, progression, balance, game audio, release); it routes to specialized sub-skills such as create-didactic-monogame for documented MonoGame (C#/.NET) games.
---

# Game development

Shared principles for any game, plus a routing table to specialized sub-skills that live in
folders next to this file. Read a sub-skill only when the task matches it.

## Routing

| If the task is... | Read |
|---|---|
| Creating or extending a didactic, fully documented 2D game with MonoGame (C#/.NET) | `create-didactic-monogame/SKILL.md` |

If nothing matches, apply the principles below with the engine or framework the project
already uses.

## Principles for any game

**Plan before building.** For a new game, write a short plan first: core loop, mechanics,
modes, progression, what can be reused from previous projects, and the decisions that
really need the user. Propose sensible defaults for the rest. Build only after approval.

**Keep the rules outside the engine.** Game rules, physics, AI and progression go in
plain code with no engine types, so they can be unit-tested, simulated and reused by
every mode. The engine layer only reads input, draws and plays sound.

**Make time deterministic.** Use a fixed time step for gameplay. Split fast motion into
sub-steps when an object can travel farther than a collider's radius in one step
(tunneling). Prefer step-size-independent formulas, such as exponential friction
`v *= exp(-k * dt)`.

**Announce, don't call.** The simulation publishes events (hit, score, foul, level up);
presentation code subscribes and reacts with sound, screen shake, particles and messages.
Debounce events that can fire every frame during continuous contact.

**Separate intent from rules.** Controllers (keyboard, mouse, gamepad, AI) return a
command describing what they want; the simulated entity enforces speed limits and allowed
areas. Every input device and every AI then obeys the same rules, and they become
interchangeable.

**Data, not code paths.** Difficulty levels, stages, modifiers and opponents are data
(records, catalogs). A new variant should be a new entry, not a new `if`.

**Seed all randomness.** Seeded generators make saves tiny (seed + progress), make bugs
reproducible and let tests replay exact situations.

**Balance by simulation, not by feeling.** Let reference AI profiles (weak, medium,
strong) play hundreds of matches against each stage's opponents, record win rates and tune
until the first stage is really easy and the last is still hard. Make AI errors grow with
speed or difficulty of the situation; an AI that never misses makes the game unwinnable.

**Design levels, not only stronger enemies.** Each stage should change rules or physics
(arena size, speed, special modifiers), so it feels new.

**Give feedback for everything that matters.** Hits, scores, warnings before penalties,
countdowns and charged abilities must be visible and audible. Offer an option to turn off
motion effects.

**Make text survive translation.** Keep every displayed string in translation files,
check that all languages have the same keys (including keys built from enum names), measure
the longest translation against the real font before trusting a layout, and wrap long
texts. Never pick random content inside a draw method: choose once and keep it.

**Ship debug tools in debug builds only.** Keys that force a win or a loss through the
normal events let you test progression quickly without affecting release builds.

**Verify honestly.** Say what was tested (unit tests, simulations, type checks) and what
was not (a real build, a playtest).
