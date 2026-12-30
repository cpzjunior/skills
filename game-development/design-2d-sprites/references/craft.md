# Illustrator craft

What separates a sprite that looks drawn by a child from one drawn by an illustrator is a
short list of named techniques. Each rule below is checkable, and the script checks the ones
marked (check). [glossary.md](glossary.md) names every technique and defect used here, adds the
ones these rules leave out (light, materials, dithering, effects, animation terms) and says
which effects the game renders instead of the sprite.

## Work in the illustrator's order

1. **Silhouette:** block the whole pose in one color. It must read at 1x: who it is, where it
   faces, what it is doing. Open `*_silhouette_x*.png`.
2. **Values:** shade in 3 to 5 grays before any color. Face, clothes and accessories must
   separate by value, not only by hue. Open `*_gray_x*.png`; if two parts merge there, they
   merge on a small screen too. (check) Two materials that touch warn when their base tones,
   the middle of each ramp, are under 10% apart in brightness and under 30 degrees apart in
   hue. A ramp's darkest tone, the outline, does not count as a border.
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
  under the chin, inside the arm), as solid shapes, with the light tone on the faces toward the
  light. Shading that darkens every edge and lights the middle is pillow shading, and tones in
  stripes of equal width along the outline are banding: both flatten the form. Dithering only
  for transparency, large fades and effects, never inside a character under 32 px
  (glossary.md, "Dithering and texture").

## Outline

- **Selective outline** (check): outline each material with a dark tone of its own ramp, not
  one black for everything. A uniform black line is the strongest amateur signal.
- **Lighter or no line where light hits:** on the lit side the outline can use the shadow
  tone, or disappear against the background. On the side away from the light it stays closed
  (check): the script warns when more than 10% of the right and bottom edge (with the light
  at the top left) is a ramp's lightest tone. Set `"light": "top-right"` when the game lights
  from the other side.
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
- **No doubled lines** (check): where two outline pixels touch only by an edge and a corner (an L of
  three), drop the corner pixel so the line stays one pixel thick. The script lists, for each
  step of a doubled staircase, the one pixel to drop; the corner of a filled shape is not a
  doubled line and is not listed.
- **Clusters, not noise:** highlights and shadows come in clusters of 2 or more pixels.
- **Anti-aliasing only toward the inside:** an intermediate tone on the inside corner of a long
  step smooths a curve from 24 px; on the outer edge it turns into a halo over the background
  (glossary.md, "Manual anti-aliasing").

## Face and hands

The face and the hands carry the expression and the action, and at sprite size each is a
handful of pixels. A sprite can pass every other rule and still look amateur because of
them: an eye and a "U" painted on a block head, arms that end in a tube. Place each of
their pixels on purpose and check them at 1x. The sizes below are starting points for a
character of 2 to 3 heads; a taller style uses the smaller end.

| Sprite height | Head | Eye | Mouth | Hand |
|---|---|---|---|---|
| 16 px | 6 to 8 px | 1 px, or 1x2 tall; no white | none, or 1 px only when the expression needs it | 1 or 2 px of skin, no fingers |
| 32 px | 10 to 14 px | 2x2 or 1x3: a pupil and 1 px of light or white | 1 to 3 px wide, 1 px tall | 2x2 to 3x3, the thumb a 1 px bump |
| 48 px | 14 to 20 px | 3x4 to 4x5: white, iris and 1 px of light; a 1 px lid line | 3 to 5 px wide, opens to 2 px tall | 4x4 to 5x5, a separate thumb, at most 3 fingers drawn as 1 px lines in the shadow tone |

- **Round the head:** cut the corners of the head's block, 1 pixel at 16 px, a 2-1 step at
  32 px, a 3-2-1 step at 48 px, and make the chin narrower than the top of the head. A head
  with square corners reads as a box.
- **Eyes on the middle line or below it:** at half the head's height they read as an adult,
  lower as young or cute. Eyes in the upper third make the face look pasted on.
- **Face in 3/4 view:** shift the eyes and the mouth toward the side the character faces.
  The far eye is 1 pixel narrower than the near one and close to the edge of the head; the
  near cheek passes the jaw line by 1 pixel.
- **Mouth in the skin's shadow tone,** not in the outline color, and centered under the gap
  between the eyes. A dark "U" on the cheek is the commonest amateur face.
- **Hands wider than the wrist:** at least the arm's width plus 1 pixel, in the skin tone,
  with a 1 px cuff or a tone change between sleeve and hand. A hand as wide as the arm
  reads as a tube. From 32 px, taper the arm too: the shoulder 1 pixel wider than the wrist.
- **Hands show the action:** a fist for effort, an open hand for surprise, fingers wrapped
  with 1 pixel in front of an object held. Draw the hand on the object, never beside it.

**Pixel by pixel at 32 px.** A head of 12x12 in 3/4 view facing right, light from the top
left, and the three hands an action needs, each 3x3 with a 1 px cuff. Keys: `o` outline,
`i` `H` `h` hair light, base and shadow, `l` `S` `s` skin light, base and shadow, `E` pupil,
`W` eye light, `c` `d` sleeve base and shadow, `k` cuff.

```
face             relaxed   fist       open
...oooooo...     .occo.    ....ooo.   .o.o...
.ooiiHHHHoo.     .ocdo.    oooolSSo   oSoSo..
.oiHHHHHHhho     .okko.    ccckSsSo   oSSSoo.
oiHHHHHHhhho     olSSo.    dddkSsso   olSSSso
oHHHHHllSSSo     oSSSso    oooooooo   .oSSo..
oHhHHlSSSSSo     osSso.               .okko..
oHhHSSWESSEo     .ooo..               .occo..
oHhsSSEESSEo                          .ocdo..
ohhsSSSSSSSo
.ohsSSSSssSo
..osSSSSSSo.
...oooooo...
```

- **Face:** the corners step in 2 then 1 at the top and 1-1-1 at the chin, so the chin is
  narrower than the top. The eyes sit on rows 6 and 7 of 12, at the middle line: the near
  eye is 2x2 with its light `W` on the lit side, the far eye 1x2 next to the edge it faces.
  The mouth is 2 px of `s`, under the gap between the eyes. A column of `s` where the hair meets
  the cheek marks the ear and the jaw.
- **Hands:** each is 3 px wide where the sleeve is 2, after a cuff `k`. They differ in shape,
  not only in color, so they read in the silhouette. Relaxed: rounded at the bottom, the
  thumb a 1 px bump on the front. Fist: a square block with a 1 px fold of `s` where the
  fingers curl. Open: two fingers apart on top and the thumb out to the side.

**Emotion with 2 to 4 pixels.** Change only these pixels and keep the rest of the face the
same, so the emotion is the one thing that changes:

| Emotion | Pixels to change |
|---|---|
| Happy | Lift each corner of the mouth 1 px, or close the eye into an arc by removing its bottom row. |
| Angry | One brow pixel or two per eye, slanting down toward the nose. |
| Sad | Brows slanting up toward the center; corners of the mouth 1 px down. |
| Surprised | Eye 1 px taller; the mouth becomes a 1 or 2 px opening. |
| Suspicious | One eye half closed (its top row in the lid tone); the mouth 1 px off center. |
| Scared | Pupils down to 1 px; a 1 px sweat drop beside the head, a deliberate detached pixel. |

Put the expression on the key frames that need it, such as the hit frame of a hurt
animation and the peak of a win, and name it in the character sheet.

## Animation

- **Key poses first:** draw the extremes (contact, passing, wind-up, hit) and check them in
  silhouette; then the in-betweens.
- **Change every frame** (check): no frame identical to the one before it, and none that
  changes less than 3% of the pixels of the one before it (counted over the pixels opaque in
  either frame). A frame that changes only one or two pixels in a walk or attack is a wasted
  frame. A body that moves one pixel changes far more than 3%, so a frame that passes can
  still read as the same pose: compare the key poses in silhouette.
- **Close the loop** (check): in a `cycle`, the last frame leads into the first. The script
  warns when the body's center jumps more at the wrap than twice the largest step between
  other frames, and, for a character, when the last frame repeats the first (the pose is held
  twice). A one-shot action (attack, hurt, win) is `"loop": "once"` and has no wrap; a simple
  back-and-forth idle can be `pingpong`, which never repeats its end frames.
- **Hold key poses with ticks, not copies:** a contact or impact pose can stay 2 or 3 times
  longer than a passing pose. Give it more `ticks` instead of a duplicate frame, which the
  check flags as identical.
- **Look at the spacing in the onion view:** each frame sits over a tinted ghost of the one
  before it. Parts that jump far in one step and barely move in the next read as a stutter;
  even steps, or steps that ease into a key pose, read as motion.
- **Anticipation:** a small move opposite to the action before it (crouch before the jump,
  arm back before the hit).
- **Squash and stretch:** the body lowers one pixel on contact and rises one pixel on
  passing; the hit frame stretches toward the target. Keep the volume: 1 px less in height is
  1 px more in width.
- **Follow-through, overlapping action and drag:** three different things. Follow-through: a
  part goes one frame past its rest position when the action stops, then settles. Overlapping
  action: parts reach a pose at different frames (the head one frame after the body). Drag:
  loose parts (scarf, cape, hair, tail) lag behind the point they hang from. The recipes below
  build each one.
- **Fast actions:** a smear frame, an impact frame and the startup, active and recovery phases
  of an attack are in glossary.md, "Animation", with their ticks; a move smaller than a pixel
  is sub-pixel animation, done by changing edge tones instead of moving pixels.
- **Arms opposite to legs** in a walk, and the arm that swings forward breaks the silhouette.

### Motion recipes

These four recipes cover what the general rules above leave stiff: a short-legged body that
has to run, cloth and hair, the head, and the limbs on the far side. Each one tells the build
script (Workflow step 5) what to offset in each frame.

**Run with a compact body.** When the legs are 3 px long or shorter, as in a character of 2
heads or less at 16 to 32 px, there is no room for a stride: the legs can only open and
close. Let the whole body carry the run instead, in a 4-frame cycle at 10 to 12 fps. Each
step gets a down frame and an up frame, and the second step swaps the legs:

| Frame | Body | Legs | Arms |
|---|---|---|---|
| 1, first step down | 1 px down and 1 px wider (squash), leaning 1 px forward | the front foot lands 1 to 2 px ahead of the pivot; the back foot 1 px behind, lifted 1 px | the arm opposite the front foot swings forward and breaks the outline |
| 2, first step up | 1 px up, back to its normal width, still leaning | both feet off the ground: the front leg tucks under the body, the back leg kicks 1 px out behind | both arms pass close to the body |
| 3, second step down | as frame 1 | as frame 1 with the legs swapped | as frame 1 with the arms swapped |
| 4, second step up | as frame 2 | as frame 2 with the legs swapped | as frame 2 with the arms swapped |

- Keep the lean in every frame and put the head 1 px ahead of the hips, because the lean is
  what says "running" when the legs cannot.
- Set `"airborne": true` on the run, because the up frames lift both feet off the baseline.
- With 6 frames, add one passing frame after each down frame, with the body at its normal
  height and the legs crossing under it. Do not go below 4: two frames read as hopping.
- Check frames 1 and 3 in silhouette: if they look the same, push the front foot and the
  forward arm 1 px further out.

**Swing for loose parts.** Build a cape, scarf, ponytail, tail or feather as a chain of 2 to
4 segments, starting at the point where it is attached. In the build script, segment `k` takes
the offset that the attachment point had `k` frames earlier, counting backwards around the
loop in a cycle. The tip therefore trails the body, and the part keeps moving for a frame or
two after the body stops.

- Moving forward, the part streams behind and rises 1 px for each segment at a run, less at
  a walk. On a stop or a landing, it swings 1 px past its rest position one frame after the
  body stops, then settles back over the next frame or two.
- In an idle, move the tip 1 px against the body's bob, so the part breathes with it.
- Give the part a different curve in every frame. If its shape stays the same and only its
  position changes, it reads as a solid piece of the body instead of cloth or hair.

**Head one frame late.** When the body changes height or stops (the lowest frame of a bob, a
landing, the end of a hit), let the head reach the new position one frame after the body.
In the script, the head's vertical offset in frame `i` is the body's offset in frame `i - 1`.
Keep the head's horizontal position with the body, or the neck seems to stretch sideways.

**Far limbs one tone darker.** In 3/4 view, draw the arm and the leg on the side away from
the viewer one step darker on their ramp: light becomes base and base becomes shadow. Stop
at the darkest tone above the outline: a far limb in the outline tone merges with the line
and reads as a hole in the body. Check the gray view: the far limb separates from the body
by value, not by an outline drawn around it.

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
