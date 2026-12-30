# Character sheet

Fill this before drawing; it is the brief every frame is checked against.

| Field | Content |
|---|---|
| Role | What it does in the game (player, chaser, item) and what the player must read at a glance |
| Style | Agreed with the user, in words: compact manga, western cartoon, 8-bit retro or chibi (see [craft.md](craft.md)) |
| Silhouette | The one shape that tells it apart: hat, tail, coat, big head |
| View and gesture | 3/4 view and the line of action (leaning forward, chest out, slumped) |
| Proportions | Height in heads (2 for cute, 3 for cartoon, 4+ for heroic) |
| Palette | A 3-tone ramp (shadow, base, light) for each main material, outline from each ramp's darkest tone, 16 colors at most, taken from the game palette when the game has one ([cast.md](cast.md)) |
| Signature trait | One detail that makes it memorable and survives at 1x |
| Pose and mood | Default stance and attitude |
| Inspirations | 2 or 3 archetypes or traits, never a named character's identifying design |
| Techniques | The named techniques from [glossary.md](glossary.md): the game style sheet's lines ([cast.md](cast.md)), then what is this sprite's own, per material and per animation |

## Translating references to existing characters

Users describe characters by reference ("a gothic Tinker Bell", "fast like Sonic"). Accept
the reference and translate it; never reproduce the character.

1. **Extract what the reference means:** body type, mood, profession, genre, era.
2. **Drop what only identifies the original:** signature outfit and colors, logos and
   letters, signature hairstyle or facial hair, name, exact accessories.
3. **Add one original signature trait** so the result is memorable on its own.
4. **Show the translated sheet** in plain words and ask if it matches what the user had in
   mind.

The test: someone who sees the sprite without the request should not name the original.

| Request | Keep | Drop | Result |
|---|---|---|---|
| Gothic Tinker Bell | tiny fairy, translucent wings, gothic mood | blonde bun, green leaf dress | small fairy with moth wings, black lace dress, silver lantern |
| Fast like Sonic | small, cocky animal built for speed | blue spikes swept back, red sneakers with a white strap, the name | lean ferret with copper fur, leather pilot cap and goggles, a dust trail behind it |

## Style question

Ask the style together with the confirmation table, in words and with options, because users
describe a look ("like a manga artist drawing in a small space") more easily than they name it:

- **Compact manga:** big head and eyes, strong simple shapes, a deliberately exaggerated gesture.
- **Western cartoon:** rounder shapes, eyes with whites, visible nose and mouth.
- **8-bit retro:** blocky, 3 or 4 colors, single-pixel eyes.
- **Chibi:** tiny body, head as big as the rest, eyes one third of the face.

Offer the one that fits the game first. A style the user names in other words is fine; write
it in the sheet in their words and translate it to proportions and faces with craft.md.

## Example

| Field | Content |
|---|---|
| Role | Chaser in a maze; the player must spot it from far away |
| Style | Compact manga: big head, simple eyes, exaggerated lean |
| Silhouette | Wide-brimmed hat and long coat |
| View and gesture | 3/4 view facing right, head ahead of the feet, determined |
| Proportions | 2 heads |
| Palette | hat #3b2d40 #5c4338 #83603f, coat #86584a #b88a56 #e0c07e, skin #c27a5e #ecb68c #fbe0b8, scarf #7e2236 #d8503f #ff9c62, trousers #1d1726 #232846 #3d4775, coat outline #4e3030 |
| Signature trait | A red scarf whose tail trails behind and keeps moving after the body |
| Pose and mood | Leaning forward, relentless |
| Inspirations | noir detective, trench coat, slow but relentless |
| Techniques | Game: key light top-left, selout, AA inside only, no dithering, no dynamic light. Own: cast shadow of the hat brim on the face, painted occlusion under the coat collar, drag on the scarf in the walk, a blink as secondary action in the idle |
