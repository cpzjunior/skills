# Touch controls

Read this when the plan includes the browser or the Android version. A web game is opened on
phones too, so touch is part of the web version, not an extra.

The plan must state each gesture in concrete terms: what it does, where, and which buttons
appear. "Touch support" is not a plan.

## Choosing the gestures

- Prefer halves of the screen, or the whole screen, to small buttons: a finger that needs no aim
  never misses. Add a button only for an action that no gesture covers.
- Measure drags from where the finger landed, not from the object. The hand then never covers what
  the player must see, and the object does not jump.
- Give a costly or irreversible action (drop a piece, fire, make a noise) its own gesture, one that
  another gesture cannot become by accident. In menus and turn-based games, ask for two taps.
- The thumb that charges is the only one sure to be free to cancel: let it slide away.
- When timing is the game, act when the finger lands, not when it leaves.
- Touch obeys the same limits as every other controller. `Core` never knows who sent a command.

Copy the closest solution. Paths are inside `src/<Game>/`:

| Gesture | Game | Start at |
|---|---|---|
| Drag an object in 2D | air-hockey-pro | `Input/TouchMallet.cs` |
| One tap action | crappy-bird | `Input/TouchBird.cs` |
| Height on one half, tap on the other | paddle-grand-master | `Input/TouchPaddle.cs` |
| Swipe that keeps the direction | seiji-man, slinky-escape | `TouchPlayerController`, `TouchSnakeController` |
| Move a piece; tap, pull and flick | shared-stack-duel | `Input/PieceTouch.cs` |
| Floating stick and tap | to-the-moon-and-beyond | `TouchExplorerController` |
| Floating stick; tap to use, hold to run | the-counterspy | `Input/AgentTouch.cs` |
| Two sticks, or automatic aim | parasite-shooter | `Input/ParasiteControllers.cs` |
| Stick and several buttons | elemental-bombs, extreme-ironing-championship | `Input/TouchStick.cs`, `Input/TouchAthlete.cs` |
| Drag to aim, hold to charge, slide to cancel | trebucket-siege | `Input/SiegeTouch.cs` |
| Tap the map, with a button that chooses the action | minezone-pathfinder | `Input/TouchController.cs` |
| Tap what is already on the screen | dice-conquest, galactic-border-control | `Rendering/TouchLayout.cs` |

## Structure

- `Input/TouchPoint.cs`: one finger (id, whether it started now, position on the virtual screen).
- `Input/InputState.cs`: `Touches`, `UsingTouch` and `ExpectTouch()`. The first finger also acts as
  the pointer. Systems report a finger as a mouse too: ignore the mouse for half a second after a
  touch, or every tap counts twice.
- `Input/<Something>Touch.cs`: the gestures, without devices, so tests can feed fingers to it.
- `Rendering/TouchLayout.cs`: positions and sizes, used by the drawing and by the input. What is
  seen is what is touched.
- Games with a control option get `ControlScheme.Touch`. Where every device works at the same time,
  touch is one more device.
- Hints that name keys or buttons get a `.touch` text in every language, read by `Services.Hint(key)`.

## Rules for the gesture code

- Follow fingers by id. The same id starting again is another finger.
- Choose the axis once per gesture and keep it, so a crooked drag never becomes another action.
- Ignore a trembling zone of 8 to 22 px, then measure from its edge. Measuring from the first point
  seen outside it loses the start of a fast drag.
- Past a limit (a wall, a maximum angle), move the origin with the finger, so turning back answers at
  once.
- Forget the fingers when the turn, the selected unit or the scene changes: they belong to the past.
- A machine slower than the finger keeps the last request until it gets there.

## Screens

Sizes are for the 1280x720 virtual screen, which a phone shows at about half that size.

- Action buttons need a radius of about 60 px or more; secondary ones, 42 px or more; the pause
  button, about 26 px. All of them react about 20 px outside the drawing.
- Menus use arcade buttons at the sides (`UI/Menu.cs`): a directional pad on the left, OK and X on
  the right. A tap on a row selects it and a second tap confirms. Rows alone are too small and too
  close to each other on a phone.
- Keep rows between x 210 and 1070 while `UsingTouch`, and check panels beside the list. Test the
  longest language at the narrower width.
- When a menu sits low (`Top >= 480`), the buttons move down with it.
- Every match has a pause button on the screen, outside the action. A phone call or another tab also
  pauses the match, through the same `Pause()` method.
- Text that must be read in detail needs a larger version, such as the document view of
  galactic-border-control.

## Tests

- Unit test each gesture, the limits, two fingers at once, a finger that changes its mind, and that
  buttons do not overlap.
- Play at least one stage by touch in a browser with a phone size: see
  [web.md](web.md#verification).
- A script proves that the controls work, not that they feel good. Force, speed and reach need a real
  thumb: say so, and ask the user to try them.
