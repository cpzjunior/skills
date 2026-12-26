# Browser version

The same game compiled to WebAssembly, in `src/<Game>.Web`. It installs nothing and opens on
computers and phones, so it is the easiest version to share. Read [touch.md](touch.md) too.

Copy the project from seiji-man (`src/SeijiMan.Web`), or from paddle-grand-master when the player
types text. Copy from the files, not from memory.

## Packages

Checked on 2026-12-26: web support exists only in a MonoGame preview. The web project uses
`MonoGame.Framework.Native` and `MonoGame.Runtime.Browser.WebGL2` 3.8.7-preview.1, and the other
projects stay on the stable version. Before a new game, check NuGet: if a stable release has web
support, propose moving to it.

## Project

- It compiles the desktop project's sources with `<Compile Include="..\<Game>\**\*.cs">`, except
  `Program.cs`, `Platform/DesktopPlatform.cs` and `Rendering/FrameCapture.cs`. A shared library does
  not work: each system compiles against a different MonoGame package.
- It is not in the solution, because it needs a workload that `dotnet test` must not require.
- A build target copies fonts and `Lang` to `wwwroot/Content`, which `.gitignore` lists. Any other
  kind of content needs a line there.
- Fonts use `TextureFormat=Color` in `Content.mgcb`.
- A game that has a class called `Web` or `Browser` needs another namespace for this project. In
  parasite-shooter it is `ParasiteShooter.Browser`.

After copying, replace every name and check: the save prefix and the JavaScript object, in both
`index.html` and `WebPlatform.cs` (games on the same site share `localStorage`); title, colors and
icon of the page.

## What is different in a browser

- **One thread.** `.Wait()` and `.Result` freeze the page, and long work freezes the frame. Split it
  with an iterator that advances a few milliseconds per frame: see `MapGenerator.Search` in
  minezone-pathfinder. The same code then runs everywhere.
- **No reflection in JSON.** Every saved type needs a line in `Settings/GameJson.cs`, and every
  `JsonSerializer` call uses it. A missing type stops the game at startup with
  `JsonSerializerIsReflectionDisabled`.
- **No files.** Saves go to `localStorage`, which some private windows refuse: `ISaveStorage` keeps
  them in memory and says that they are temporary. There is no F2 or F3 capture.
- **No quit.** `CanQuit` is false and the menu hides the item. `HasWindow` is false too, and hiding
  the window option moves the rows below it, which matters to anything drawn beside a fixed row.
- **Sound and fullscreen need a click.** Keep the play button of the page. iPhones have no fullscreen
  for pages.
- **Typing on a phone** needs `AskTextAsync`, which opens the browser's dialog.
- The focus event can arrive while loading, before any scene exists: check for null in `OnDeactivated`.
- Leave the initial size to `IGamePlatform.SetUpScreen`.

## Build and test

```bash
dotnet workload restore src/<Game>.Web/<Game>.Web.csproj
dotnet tool install -g dotnet-serve
dotnet publish src/<Game>.Web -c Release -o artifacts/web
dotnet serve -d artifacts/web/wwwroot -p 8080
```

The site does not open with a double click on `index.html`; it needs a web server. For a release, use
`./scripts/publish.ps1 -Web`. The package goes to itch.io or GitHub Pages as it is.

## Verification

1. Serve the site from the release package, not from the build folder: trimming errors appear only there.
2. Desktop size: menus, one match, reload (settings and progress must stay), resize, no console errors.
3. Phone size (844x390, touch): every menu, text fields, every gesture and button, pause, and the
   automatic pause when the page loses focus.
4. In the longest language, look at the screens again.

An agent can play by touch with Playwright: open a phone-sized context and send
`Input.dispatchTouchEvent` through a CDP session, which supports several fingers. To know what to do,
make a temporary copy of the sources where the scene writes its state, and the command that the
game's own bot would give, to `localStorage`. Slow that copy down, because the round trip takes tens
of milliseconds. Never leave this code in the game. When the bot loses, find out whether the cause is
the delay or the control before changing either.
