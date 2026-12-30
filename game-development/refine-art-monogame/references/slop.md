# Signs of generated-looking art

Each sign with what to look for, why it reads as unfinished and the usual fix. The audit
script measures the ones marked (measured); judge the rest by looking at the captures.

## Color

- **Framework default colors** (measured: `default`): `Color.CornflowerBlue` clear,
  `Color.Red`, `Color.Lime`, `Color.Yellow`, pure primaries. They are the first values an
  agent types, so players have seen them in every prototype. Fix: one palette of 12 to 32
  colors in ramps (dark, base, light per material), picked for the concept's tone.
- **Neon everywhere** (measured: `neon`): most pixels fully saturated and bright, often on
  black. Nothing stands out when everything does. Fix: keep saturation for what the player
  must notice (player, hazards, pickups) and mute the background and frames.
- **Too many close colors** (measured: `near-duplicates`): two tones that differ by a few
  values look like a mistake, not a choice. Fix: merge them into one ramp tone.
- **Flat fills**: shapes with one color and no light. Fix: a 3-tone ramp with one light
  direction for the whole game (design-2d-sprites).
- **Pillow shading**: every edge dark and the middle light, whatever side the light is on.
  The form looks inflated and the light has no direction. Fix: light tone on the faces toward
  the game's light, shadow on the faces away from it (design-2d-sprites, `glossary.md`).
- **Banding**: shading in stripes of equal width that follow the outline, so forms read as
  rings. Fix: shadow shapes that follow the form, of varied widths (design-2d-sprites,
  `glossary.md`).

## Edges and scale

- **Blur** (measured: `soft edges`, `colors`): linear filtering or a non-integer scale
  smears pixel art; thousands of colors in a capture of a 16-color game is the sign. Fix:
  `SamplerState.PointClamp` and integer scales (monogame-art.md).
- **Mixed pixel sizes** (measured: `blocks`): a sprite at 3x next to one at 2x, or text at
  1.5x. The screen looks assembled from different games. Fix: one pixel scale for the world,
  another fixed one at most for the UI.
- **Anti-aliased sprite edges** (measured: `partial alpha`): half-transparent pixels on a
  pixel-art sprite turn into dark or light halos over the background. Fix: alpha 0 or 255
  only.
- **Gradients and glows for depth**: radial glows behind every object, vertical gradients on
  every panel. They replace drawing with an effect. Fix: shading in the sprite; one effect
  only where the game needs attention (a charged ability, a warning).

## Shapes and sprites

- **Primitive shapes**: rectangles and circles as characters and objects. Fine for a
  prototype, but the concept's tone never shows. Fix: sprites with silhouettes that say what
  each thing is.
- **No animation**: objects slide without moving. Fix: 2-frame idle, a few walk or action
  frames, a squash or flash on hit.
- **Front view and symmetry**: characters stiff and mirrored. Fix: 3/4 view and a line of
  action (design-2d-sprites craft).
- **Black outline around everything**: Fix: outline from each material's darkest tone.

## Text and UI

- **One font at every size**: the default `SpriteFont` scaled up for titles turns blocky or
  blurry. Fix: a font that fits the tone, built as one SpriteFont per size used.
- **Everything centered, same-size buttons, same spacing**: no hierarchy, so the eye has no
  path. Fix: a clear title, a primary action that stands out, grouped options, aligned left
  where lists are long.
- **Plain rectangles as panels**: Fix: 9-slice frames drawn in the palette, with a corner
  and a border that match the sprites.
- **Emoji or symbols as icons** and text such as "GAME OVER!!!" in caps with exclamation
  marks: they read as placeholders. Fix: drawn icons; short words in the game's voice.
- **Text that overflows or collides** in the longest language: Fix: measure with the real
  font and wrap or shrink to the next built size.

## Composition

- **Empty, flat background**: one color behind everything. Fix: a low-contrast layer that
  sets the place (the concept's setting) without competing with the action.
- **Effects on the whole screen**: shake, flashes and particles at every event make the
  important ones invisible. Fix: scale feedback to the event.
- **Inconsistent light**: shadows to the right on one sprite, to the left on another. Fix:
  one light direction, written in the plan.
