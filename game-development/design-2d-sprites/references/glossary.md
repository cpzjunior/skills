# Technical vocabulary

A vague brief ("make it look metallic", "a heavy hit", "glowing") gets a vague drawing. Each
term below names one effect and turns it into pixels: what it gives, when to use it, how to
place it in the grid and how to check it. Pick the terms before drawing, write them in the
character sheet's `Techniques` field, and use the same names in the review, so a defect is
named and fixed instead of described.

Terms that a rule in [craft.md](craft.md) already enforces point to that rule; this file adds
the name and the cases the rule does not cover.

## 3D terms and their 2D equivalents

Users who know 3D ask for its effects. Translate the request to the 2D term, and say whether
the sprite paints it or the game renders it.

| 3D term | 2D equivalent | Where it lives |
|---|---|---|
| Detailed mesh, high poly | Detail density: more pixels of detail where the eye goes | Painted |
| Physical materials, PBR | Material recipe: contrast, specular and edges per material | Painted |
| Normal map | 2D normal map: a second image per frame that a shader lights | Game (shader) |
| Shadow map, cast shadows | Cast shadow painted inside the sprite; drop shadow as its own sprite; dynamic 2D shadows | Painted, or game (code) |
| Ambient occlusion | Painted occlusion in folds and contacts | Painted |
| Volumetric light, god rays | Light shafts drawn as an effect with dithering; additive light in a shader | Painted effect, or game (shader) |
| Bloom, emissive glow | Painted halo of solid pixels; bloom in a shader | Painted, or game (shader) |
| Rim light, fresnel | Rim light: 1 px of light tone on the edge away from the key light | Painted |
| Toon or cel shading | The default of pixel art: shading in solid bands of a ramp | Painted |
| Depth of field, parallax | Background layers that scroll at different speeds | Game (code) |
| Texture atlas | Sprite sheet | Painted (the script writes it) |

## Light and volume

- **Key light:** the one fixed light of the game (craft.md, "One fixed light"). Write its side
  in `"light"` and in the game style sheet, so every sprite agrees.
- **Color ramp:** the tones of one material from dark to light, listed in `"materials"`.
  Three tones at 16 to 32 px; a fourth (a highlight) from 32 px or for a shiny material.
- **Hue shifting:** each step of the ramp turns the hue, about 15 degrees toward blue or
  purple going darker and toward yellow or orange going lighter, and the base tone is the most
  saturated. Grid: pick the three colors before drawing, never darken a tone with black.
  Check: in the palette, the tones form a curve in hue, not a straight line to black.
- **Form shadow:** the shadow a form casts on itself, on the faces turned away from the key
  light (bottom and the side opposite the light). Grid: one solid shape of the ramp's dark
  tone along those faces.
- **Core shadow, terminator:** where the form turns from light to shadow. On a round form
  (head, arm, barrel) the darkest band sits a pixel or two inside the shadow side, not on the
  edge, because the edge gets bounce. Use from 32 px; below that, the form shadow is enough.
- **Reflected light, bounce:** light from the ground or a nearby surface on the shadow side.
  Grid: the 1 px row or column next to the outline on the shadow side goes back to the base
  tone, under the core shadow. Use from 32 px and only on round forms.
- **Cast shadow:** the shadow one part throws on another (the hat brim on the face, the arm on
  the body). Grid: a solid shape in the shadow tone of the material underneath, with a hard
  edge, offset away from the light. It shows depth more than any other shading.
- **Painted occlusion:** the darkest tone above the outline in creases and contacts that the
  light cannot reach whatever its side: under the chin, the armpit, between the legs, where a
  belt meets the body. Grid: 1 px of the ramp's darkest tone, never the outline color, or the
  crease reads as a hole.
- **Specular highlight:** the mirror reflection of the light on a shiny surface. Grid: a
  cluster of 1 to 2 px, lighter than the ramp's light tone, near white with the light's hue,
  on the form's lit side. Only on metal, glass, wet surfaces, eyes and glossy hair; on cloth
  or skin it makes plastic.
- **Rim light:** a thin line of light on the edge away from the key light, from a second
  light behind the subject (magic, fire, a backlit sky). Grid: replace the outline with the
  ramp's light tone, or the second light's color, on 2 to 5 px of that edge. Use it only when
  the scene has that second light, and write it in the style sheet, because one sprite with a
  rim light in a cast without it looks lit from another game.
- **Value grouping:** big areas of close values, so the sprite reads as a few shapes and not
  as noise. Check: the gray view shows 3 to 5 clear groups (craft.md, "Values").

## Materials

The 2D version of physical materials is a recipe per material. Apply it inside the ramp.

| Material | Contrast in the ramp | Highlight | Edges and texture |
|---|---|---|---|
| Polished metal | High: dark to near white, few middle pixels | Specular cluster, sharp; a dark band reflecting the ground | Hard edges, clean lines, no texture |
| Rough metal, stone | Medium | None, or 1 px | Small clusters of the dark tone as dents or grain |
| Leather | Medium | Soft: the light tone, no near white | Rounded edges, a seam line in the shadow tone |
| Cloth | Low: tones close together | None | Folds as shadow shapes starting at seams and joints |
| Skin | Low, warm: the shadow tone toward red | None, or 1 px on the nose or forehead from 48 px | Soft edges, no lines inside the face but the mouth |
| Hair | Medium | A band of light tone across the strands; specular only for glossy hair | Clumps with pointed ends, not single strands |
| Glass, water, ice | High | Specular plus a diagonal reflection line | Light outline on the lit side, transparency with dithering (below) |
| Wood | Medium, warm | None | Grain as long thin clusters along the wood, never single pixels |

## Lines and edges

- **Selout (selective outline):** the outline of each material in a dark tone of its own ramp
  (craft.md, "Selective outline").
- **Inner lines:** lines inside the silhouette (a fold, a sleeve edge) in the shadow tone,
  never the outline color (craft.md).
- **Manual anti-aliasing (AA):** one intermediate tone placed by hand on a curve or diagonal,
  so the steps read smoother. Grid: on a step of 2 px or more, put 1 px of a tone between
  the line and the fill on the inside corner of the step, toward the fill. Never on the outer
  edge against transparent pixels, because the background changes and the AA pixel turns into
  a halo. Use it on long curves from 24 px; at 16 px it blurs the shape. Check: the AA pixel
  touches the line and the fill, and it is a tone of one of their ramps.
- **Pixel-perfect line:** a line one pixel thick with regular steps (craft.md, "Regular steps"
  and "No doubled lines").
- **Jaggies:** the defect of irregular steps (1-3-1) on a curve or diagonal. Fix: even the
  steps, then add AA if the size allows.
- **Clusters:** groups of 2 or more pixels of one tone; the unit of pixel art, not the single
  pixel (craft.md, "Clusters, not noise").

## Dithering and texture

- **Dithering:** two tones mixed in a pattern to suggest a third or a fade. Use it only for:
  transparency without alpha (ghost, glass, smoke, water), a large smooth transition (sky,
  fog, a background gradient, an effect that fades), and a retro style that asks for it. Not
  inside a character under 32 px, where it reads as noise.
- **Checker dither (50%):** alternate the two tones pixel by pixel, like a chessboard. Grid:
  `abab` over `baba`. For see-through, alternate the material's tone with transparent `.`:
  the background shows through half the pixels and the sprite keeps alpha 0 or 255.
- **Ordered dither (25%, 75%):** one pixel of the second tone in every 2x2 block for 25%,
  three for 75%. A fade goes 0, 25, 50, 75, 100% in bands at least 2 px tall.
- **Stipple:** scattered clusters for a rough surface (stone, rust, dirt). Keep the clusters
  apart by one pixel and never as single dots everywhere.

## Named defects

Use these names in the review, with the fix.

- **Pillow shading:** dark on every edge and light in the middle, ignoring the light's side.
  It is the commonest sign of an amateur sprite after the black outline. Fix: move the light
  tone to the faces toward the key light and the shadow to the faces away from it.
- **Banding:** tones in parallel stripes that follow the outline, each the same width, so the
  form reads as rings. Fix: vary the widths, let the shadow shape follow the form instead of
  the outline, and merge bands into clusters.
- **Muddy color:** a tone darkened or lightened with black or white only. Fix: hue shifting.
- **Noise:** single pixels that are neither a deliberate detail nor part of a cluster
  (craft.md, "No orphan pixels").
- **Halo:** a ring of soft or partially transparent pixels around the sprite, from AA on the
  outer edge or from blur. Fix: alpha 0 or 255 only, AA only toward the inside.
- **Flat fill:** one tone for a whole material. Fix: the ramp.
- **Tangent:** two edges that just touch (a hand edge on the body outline, a hat on the frame
  border), so the shapes merge. Fix: overlap clearly or leave 1 px of gap.

## Detail density

The 2D version of a detailed mesh: how many pixels of detail a sprite spends, and where.

- Spend detail where the eye must go (face, hands, the weapon, the signature trait) and keep
  the rest in big value groups. A sprite detailed everywhere reads as noise at 1x.
- Keep the same density across the cast: one sprite with twice the detail per pixel looks
  pasted in from another game. Write the density in the style sheet in words ("eyes 2 px,
  no fingers under 32 px, folds only on the coat").

## Animation

Timing is how long each frame stays (`fps`, or `ticks` per frame where the animation has
them, sizing.md). Spacing is how far a part moves between frames. Most stiff animation is a
spacing problem, so check spacing by comparing consecutive frames over each other.

- **Key pose, extreme:** the poses that tell the action (contact, wind-up, hit). Draw them
  first and check them in silhouette (craft.md, "Key poses first").
- **Breakdown:** the pose between two keys that decides how the motion travels (an arm that
  bends before it extends). Draw it before the in-betweens.
- **In-between:** the frames that fill the spacing. At sprite size most animations have none.
- **Pose to pose:** draw keys, then breakdowns, then in-betweens; the default here, because
  the build script places parts by offsets per frame.
- **Ease in, ease out (slow in, slow out):** smaller steps near a key pose and bigger in the
  middle. Grid: a part that travels 9 px in 5 frames moves 1, 2, 3, 2, 1 px instead of
  2, 2, 2, 2, 1. A hit eases in to the wind-up and snaps out of it.
- **Arcs:** a limb, the head and a jump move along a curve, not a straight line. Grid: in the
  build script, take the offsets from points on a curve (a circle around the shoulder for an
  arm). Check: the positions of the hand across frames, drawn over each other, form an arc.
- **Anticipation:** a move opposite to the action before it (craft.md). Hold it a little
  longer than the action, so the player reads what is coming.
- **Squash and stretch:** the body squashes on contact and stretches into fast motion
  (craft.md). Keep the volume: when it loses 1 px of height it gains 1 px of width, or it
  reads as shrinking.
- **Follow-through:** a part keeps going past the point where the main action stops (the arm
  after a punch, a cape after a stop), then settles back. Grid: one frame past the rest
  position, then back.
- **Overlapping action:** parts move at different rates, so they do not stop together (the
  head one frame late, craft.md "Head one frame late").
- **Drag:** a loose part lags behind the part it hangs from (the tip of a tail or scarf takes
  the offset of the attachment point some frames earlier, craft.md "Swing for loose parts").
- **Secondary action:** a small motion that supports the main one without competing (a blink
  in the idle, a breath, the scarf in the walk).
- **Smear frame:** one frame of a fast motion where the moving part is stretched along its
  path, as one shape in its own color. Grid: draw the weapon or limb from its start position
  to its end position as one solid band, narrowing toward the start, for one frame. Give it
  the shortest time of the animation (2 to 4 ticks) so the eye merges it.
- **Multiples, afterimage:** two or three copies of the moving part along its path in the
  same frame, each darker or dithered toward the start. Use for a fast dash or spin where a
  smear would hide the shape.
- **Impact frame:** the most extreme pose of a hit, the frame where the attack connects. Hold
  it longer than the frames around it. Freezing the whole game for a few frames on impact
  (hit stop) is game code, not a frame of the sprite.
- **Startup, active, recovery:** the three phases of an attack. Startup is the anticipation,
  active is the smear and the impact, recovery is the return to idle. Give startup and
  recovery more time than active, so the hit reads fast and fair.
- **Moving hold:** a held pose where one small part keeps moving (a cape, a flame, a breath),
  so the sprite stays alive without a new pose.
- **Sub-pixel animation:** suggesting a move smaller than one pixel by changing the tones on
  an edge instead of moving pixels. Grid: in a 16 px idle, light the top edge of the chest one
  tone in frame 1 and leave it in base tone in frame 2, so it seems to rise half a pixel. Use
  it where moving 1 px is too much (small idles, a slow float, a blinking eye).
- **Walk positions:** contact (both feet on the ground, the stride at its widest), down (the
  body lowest, weight on the front foot), passing (one leg passes the other, the body back up)
  and up (the body highest, pushing off). A 4-frame walk uses contact and passing for each leg.
- **Cycle, ping-pong, one-shot:** the three loops (`"loop"`, SKILL.md "Sprite file").

## Effects (`kind: effect`)

- **Build-up, peak, dissipation:** the three phases of an effect. Build-up is small and fast,
  the peak is the biggest and brightest frame, dissipation breaks into smaller clusters and
  fades with dithering. Give the peak the shortest time and dissipation the longest.
- **Flash frame:** one frame where the target is drawn in one light color (its silhouette in
  white or the palette's lightest tone) when hit. Draw it as a frame when the game cannot tint;
  otherwise the game tints the sprite (below).
- **Color cycling:** the colors of a shape rotate through a ramp frame by frame (lava, water,
  a glowing rune) while the shape stays still. Grid: copy the frame and shift each tone one
  step along the ramp per frame.
- **Painted glow:** a halo of solid pixels around a bright source, one ramp step darker per
  pixel away from it, or checker-dithered against transparent pixels. Never pixels with
  partial alpha.
- **Light shafts (painted god rays):** diagonal bands of the light's color, checker-dithered
  against transparent pixels, wider at the far end. A separate effect sprite drawn over the
  scene, not part of a character.

## Done in the game, not in the sprite

These need a shader or game code. The sprite cannot fake them, so say so to the user, say what
the game needs and what the sprite delivers. Painted light and dynamic light do not mix on the
same sprite: a sprite shaded from the top left looks wrong under a torch on its right. Choose
one per game and write it in the style sheet.

| Technique | What the game needs | What the sprite delivers |
|---|---|---|
| 2D normal map with dynamic light | A second image per frame with the surface directions as colors, and a lighting shader (`Effect`) in MonoGame | Flatter shading (form only, no fixed key light), and the normal map, which this skill does not draw yet |
| Dynamic 2D shadows | Code that casts shadows from the lights against the level's walls or tiles | Nothing extra |
| Drop shadow | A dark ellipse drawn under the pivot, by code or as its own sprite (`kind: object`) | Keep it out of the character's frames, so mirroring and the baseline stay correct |
| Bloom, glow | A shader that blurs and adds the bright pixels | The bright source in the palette's lightest tones |
| Additive light, volumetric light | A shader with additive blending | The light's color in the palette |
| Parallax | Background layers that scroll at different speeds | Each layer as its own sprite or tile set, with lower contrast the farther it is |
| Hit flash, tint | Drawing the sprite with a color in `SpriteBatch.Draw`, or a shader that fills it with white | Nothing extra; a flash frame only if the game cannot do it |
| Palette swap | A shader that maps the sprite's colors to another palette, or recolored copies made at load | Distinct tones per material, so each maps cleanly |
| Outline by shader | A shader that draws a line around the opaque pixels | No painted outline on the edges the shader covers, or the line doubles |
| Dissolve, fade out | A shader with a noise threshold, or dithered frames | Nothing extra, or the dithered frames |
| Screen shake, hit stop | Game code | Nothing extra |

## The game style sheet

To keep a whole game consistent, write the terms the game uses once, in the game palette
file's `"style"` list ([cast.md](cast.md#the-game-style-sheet)), and give every sprite the same
list. A few lines are enough:

```text
key light: top-left | outline: selout, lighter on the lit side | AA: inside only, from 24 px
dithering: effects and transparency only | rim light: only on magic | specular: metal and eyes
drop shadow: separate sprite | dynamic light: none | detail: eyes 2 px, no fingers under 32 px
```

A new sprite copies these lines into its character sheet's `Techniques` field and adds only
what is its own (a material, an effect of one animation).
