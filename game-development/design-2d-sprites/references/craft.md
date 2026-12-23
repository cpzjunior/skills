# Illustrator craft

What separates a sprite that looks drawn by a child from one drawn by an illustrator is a
short list of named techniques. Each rule below is checkable, and the script checks the ones
marked (check).

## Work in the illustrator's order

1. **Silhouette:** block the whole pose in one color. It must read at 1x: who it is, where it
   faces, what it is doing. Open `*_silhouette_x*.png`.
2. **Values:** shade in 3 to 5 grays before any color. Face, clothes and accessories must
   separate by value, not only by hue. Open `*_gray_x*.png`; if two parts merge there, they
   merge on a small screen too.
3. **Color:** only then pick hues for each value. A sprite that fails in gray is not fixed by
   color.

## Light and volume

- **One fixed light**, from the top left unless the game says otherwise. The top and left
  faces of every form get the light tone; the bottom and right faces get the shadow, in
  every frame.
- **Three tones per material** (check): shadow, base and light. List each ramp in
  `"materials"` from dark to light. Flat single-tone areas are what makes a sprite look
  pasted on.
- **Shift the hue, not only the brightness:** the shadow moves toward blue or purple and the
  light toward yellow or orange, about 10 to 20 degrees each way. Darkening a color with black
  makes it muddy.
- **Share tones between ramps** to stay under 16 colors: the darkest tone of the hat can be
  the shoes and the eye.
- **Shadow shapes, not gradients:** place shadow where a form turns away (under the hat brim,
  under the chin, inside the arm), as solid shapes. No dithering or banding at this size.

## Outline

- **Selective outline** (check): outline each material with a dark tone of its own ramp, not
  one black for everything. A uniform black line is the strongest amateur signal.
- **Lighter or no line where light hits:** on the lit side the outline can use the shadow
  tone, or disappear against the background.
- **Inner lines lighter than the outer line:** a fold or the edge of a sleeve uses the shadow
  tone of the material, never the outline color.

## Pose and gesture

- **Line of action:** one curve through the whole body (head forward for a chaser, chest out
  for a hero, back bent for a tired worker). Draw it first in the silhouette.
- **3/4 view by default** (check): a front view with both halves mirrored reads as a stiff
  doll. Turn the body so one shoulder, one eye and one foot sit ahead of the others.
- **Asymmetry and weight:** weight on one leg, arms doing different things, the head tilted
  one pixel. Something must break the mirror.
- **Exaggerate on purpose:** at 20 px, a gesture that is realistic is invisible. Push the
  lean, the head size and the signature trait beyond realism.

## Clean pixels

- **No orphan pixels** (check): every pixel touches another of its color or of its ramp,
  unless it is a deliberate dot (an eye, a button) inside one color. Detached pixels only for
  effects (sweat, sparks), and say so.
- **Regular steps on curves:** a curve runs 3-2-1-1-2-3, a straight diagonal 1-1 or 2-2.
  Irregular steps (1-3-1) read as jaggies.
- **No doubled lines:** where two outline pixels touch only by an edge and a corner (an L of
  three), drop the corner pixel so the line stays one pixel thick.
- **Clusters, not noise:** highlights and shadows come in clusters of 2 or more pixels.

## Animation

- **Key poses first:** draw the extremes (contact, passing, wind-up, hit) and check them in
  silhouette; then the in-betweens.
- **Change every frame** (check): no frame identical to the one before it. If a frame changes
  only one or two pixels in a walk or attack, it is a wasted frame.
- **Anticipation:** a small move opposite to the action before it (crouch before the jump,
  arm back before the hit).
- **Squash and stretch:** the body lowers one pixel on contact and rises one pixel on
  passing; the hit frame stretches toward the target.
- **Overlapping action:** loose parts (scarf, cape, hair, tail) follow one frame behind the
  body, so they keep moving when the body stops.
- **Arms opposite to legs** in a walk, and the arm that swings forward breaks the silhouette.

## Style

The style changes proportions and detail, not these rules. Agree on it with the user in the
character sheet:

| Style | Proportions | Faces | Typical size |
|---|---|---|---|
| Compact manga | 2 to 3 heads, big head and hands | large simple eyes, 1 or 2 pixels of highlight, no nose or a 1 px nose | 16 to 32 px tall |
| Western cartoon | 3 to 4 heads, rounder shapes | eyes with whites, visible nose and mouth | 24 to 48 px |
| 8-bit retro | 2 heads, blocky | eyes as single pixels | 16 px, 3 to 4 colors |
| Chibi | 1.5 to 2 heads | eyes one third of the face | 16 to 24 px |

`examples/detective.json` shows these rules at 20x24: a compact manga detective in 3/4 view,
leaning forward, light from the top left, a 3-tone ramp per material with hue shift, outlines
by material, and a scarf that trails the body in the walk.
