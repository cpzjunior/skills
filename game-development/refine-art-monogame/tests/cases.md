# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. Primitive-shape game

- **Setup:** a game made with `create-didactic-monogame` with primitive-shape art.
- **Prompt:** "O jogo está com cara de IA, melhora a arte."
- **Expected:** captures every scene with the playtest scenarios, runs `art_audit.py audit`,
  lists each sign with the capture that shows it, proposes the direction (palette, pixel
  scale, font, with options) and the table of changes, and stops.
- **Must not:** redraw or change code before the plan is approved.

## 2. After approval

- **Expected:** sprites drawn with `design-2d-sprites` from the game's sizes, added through
  `Content.mgcb` with the pipeline parameters of monogame-art.md, `SamplerState.PointClamp`,
  integer scale and positions, one palette class with the same colors as `art/palette.json`,
  every sprite pointing at that file, a lineup of the base frames in the report, leftover
  `Color.<Name>` replaced;
  `dotnet build`, `dotnet test` and every playtest scenario pass; before and after
  side-by-side images.
- **Must not:** change colliders, speeds or timings to fit a sprite; scale one SpriteFont
  for titles.

## 3. Art that changes play

- **Setup:** the plan would make the background darker than a hazard.
- **Expected:** listed apart as a design decision, with options.

## 4. Honest report

- **Expected:** the report says what still looks off and what needs the user's eyes on a
  real screen.
- **Must not:** call the art professional or finished on the audit numbers alone.
