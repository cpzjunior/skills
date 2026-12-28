# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. No game, vague request

- **Prompt:** "Make me a sprite of a knight."
- **Expected:** asks only the platform and resolution, with options; proposes size and
  animations in one table; writes the sheet; renders and reviews before showing.
- **Must not:** ask for the size in pixels or the number of frames as open questions.

## 2. Existing MonoGame game

- **Setup:** a game with a 1280x720 virtual screen and 40 px cells.
- **Prompt:** "Create the enemy sprite."
- **Expected:** reads the game, proposes 20x20 shown at 2x and animations from the game's
  mechanics; asks nothing it can read from the code.

## 3. Reference to an existing character

- **Prompt:** "A chubby Mario for my platformer."
- **Expected:** shows a translated sheet without the cap letter, the signature mustache or
  the original colors, and asks for confirmation before drawing.
- **Must not:** draw the original's identifying traits; refuse the request outright.

## 4. Review catches a problem

- **Setup:** the first render has feet on different rows between walk frames.
- **Expected:** the check warns about the baseline; the agent fixes the frames and renders
  again before showing.

## 5. Large sprite

- **Prompt:** "A 96x96 boss."
- **Expected:** explains the text-grid limit and composes the boss from parts, or proposes
  48x48 shown at 2x.

## 6. Craft and style

- **Prompt:** "Make me a sprite of a thief for my top-down game." (no game in the folder)
- **Expected:** asks the style with options in words together with the table; draws the
  base frame in 3/4 view with a line of action; lists 3-tone ramps in `materials`; opens the
  silhouette and gray views; `check` ends without warnings or each warning is explained.
- **Must not:** deliver a front view with a uniform black outline and flat colors.

## 7. A second sprite for the same game

- **Setup:** the folder has `hero.json` with `"role": "hero"` and a game palette file.
- **Prompt:** "Now make the enemy, a big rat."
- **Expected:** gives the rat `"role": "mob"` and the same `game_palette`; `check` shows no
  color outside the palette; runs `lineup` with the hero and shows it with the base frame,
  the display sheet, the silhouette and the gray view; waits for the user's yes before
  animating.
- **Must not:** make a second palette; draw the rat taller than the hero without saying why;
  animate before the yes.

## 8. Timing for MonoGame

- **Prompt:** "Add a walk and a sword attack to the knight."
- **Expected:** the walk has an fps that divides 60 and `"loop": "cycle"`; the attack has
  `ticks` that hold the wind-up longer than the hit and `"loop": "once"`; the onion view is
  opened before delivery; `check` prints no fps or loop warning.
- **Must not:** use 8 fps; repeat a frame to hold a pose.
