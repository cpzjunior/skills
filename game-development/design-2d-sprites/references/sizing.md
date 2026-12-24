# Inferring size and frames

Users rarely know the sprite size or how many frames an animation needs, and asking them
gives guesses. Derive both, then show them in one table to confirm, unless an approved art
plan already fixed them (SKILL.md, step 1).

## Source of the numbers

1. **A game exists:** read its virtual resolution, tile or cell size, camera zoom and the
   speed of moving objects from the code or docs.
2. **No game:** ask only two things, with options: platform (PC, mobile portrait, mobile
   landscape, web, handheld) and target resolution (suggest 1280x720 for PC and web,
   720x1280 for mobile portrait, 320x180 or 480x270 for a deliberately retro look).

## Sprite size

The character should occupy about one tile or cell, or 1/10 to 1/15 of the screen height
for a side view.

| Screen (virtual) | Tile or cell | Suggested character | Draw at, then scale by |
|---|---|---|---|
| 320x180 | 16 | 16x16 or 16x24 | 1x |
| 480x270 | 16 to 24 | 16x24 or 24x32 | 1x |
| 1280x720 | 40 | 20x20 drawn, shown 2x | 2x |
| 1280x720 | 64 | 32x32 drawn, shown 2x | 2x |
| 720x1280 (mobile portrait) | 48 to 64 | 24x32 drawn, shown 2x | 2x |

Draw small and scale by whole numbers with point sampling: a 20x20 grid shown at 2x reads
better than a 40x40 grid with twice the detail, and it is half the work to keep consistent.

## Animations and frames

Start from the mechanics: each player-visible state needs an animation, and nothing else.

| Mechanic or state | Animation | Frames |
|---|---|---|
| Stands still | idle | 2 (breathing or blink) |
| Walks or runs on a grid or floor | walk | 4 |
| Moves fast | run | 6 |
| Jumps | jump | 1 up, 1 down (`airborne`) |
| Gets hit, caught or loses a life | hurt | 2 to 3 |
| Attacks or uses an ability | action | 3 (wind-up, hit, recover) |
| Wins or celebrates | win | 2 to 4 |
| Top-down movement in 4 directions | walk per direction | 4 each; draw left, mirror for right |

Fps: idle 2 to 4, walk 8, run 12, action 12.

An object that turns freely, such as a boat or a car seen from above, either has its headings
drawn one by one (8 headings, `kind: object`) or is one sprite rotated in real time. Draw the
headings when the sprite is small (up to about 24 px) or its light must stay fixed, because
rotating pixel art in real time breaks the pixel grid and turns the light with the object;
rotate in real time when the sprite is large, lit from above, or turns smoothly through many
angles, and snap the angle to steps of 22.5 or 45 degrees to keep the edges clean.

Drawn headings go in one fixed order, so the game and the sheet agree: frame 0 points east
(right), and each next frame turns 45 degrees counterclockwise as seen on screen (east,
northeast, north, northwest, west, southwest, south, southeast). The game picks the frame from
the movement direction with `index = ((int)MathF.Round(MathF.Atan2(-dy, dx) / (MathF.PI / 4)) % 8 + 8) % 8`;
`dy` is negated because screen y grows downward, and the `+ 8` keeps negative angles in 0 to 7.

## Confirmation table

| Item | Proposal | Why |
|---|---|---|
| Size | 20x20, shown 2x | 40 px cells at 1280x720 |
| Animations | idle 2, walk 4, caught 3 | mechanics: maze movement, being caught |
| Palette | 6 colors + outline | reads at 1x |
