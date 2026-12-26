# Android version

Optional: build it only when the user asks. The browser version already runs on phones without
installing anything, and Google is making the installation of an APK from outside the stores harder.
Nothing else in this skill depends on this file.

## Who can install the APK

Checked on 2026-12-26 in Google's
[FAQ](https://developer.android.com/developer-verification/guides/faq). Check it again before
promising anything to a player: these rules are changing.

- Since 2026-09-30, apps in participating stores in Brazil, Indonesia, Singapore and Thailand must
  come from verified developers. Direct installation, such as an APK from GitHub, is not covered yet.
- The global rollout begins in 2027. After it reaches a phone, an unregistered app installs only
  through ADB, which has no wait, or after the player enables the "advanced flow", with a 24-hour wait.
- A limited distribution account is free, asks for no identity document and covers up to 50 devices
  that the developer authorizes: good for testers, not for a public release. A full account costs
  US$ 25 and verifies the developer's identity.

Tell the user this when the plan includes Android. Registering is the user's decision.

## Project

`src/<Game>.Android`, copied from seiji-man, or from paddle-grand-master when the player types text.

- It uses the stable `MonoGame.Framework.Android` and compiles the desktop sources with
  `<Compile Include>`, with the same exclusions as the web project. It is not in the solution.
- Replace every name, then check `ApplicationId`, `ApplicationTitle`, `strings.xml` and the icon.
- The version is read from the desktop project; 1.3.0 becomes the number 10300.
- Its namespace is `<Game>.Droid`, because `<Game>.Android` would hide the system's `Android`.

## What is different on a phone

- The "back" of Android arrives as the gamepad's Back button. In a menu it goes back; during a match
  it must pause. Test both, and do not count it as a gamepad in use.
- Ask before quitting (`AsksBeforeQuitting`): closing at once looks like a crash.
- `Window.TextInput` does not exist. Text comes from a dialog, through `AskTextAsync`.
- Pause when the app goes to the background.
- The app is always fullscreen, in landscape, without F2 and F3.

## Installation, once per computer

Visual Studio and .NET MAUI are not required. In PowerShell:

```powershell
dotnet workload install android
dotnet build src/<Game>.Android -t:InstallAndroidDependencies -f net10.0-android "-p:AndroidSdkDirectory=C:\android\sdk" "-p:JavaSdkDirectory=C:\android\jdk" -p:AcceptAndroidSDKLicenses=True
[Environment]::SetEnvironmentVariable('ANDROID_HOME', 'C:\android\sdk', 'User')
[Environment]::SetEnvironmentVariable('JAVA_HOME', 'C:\android\jdk', 'User')
```

Close every terminal and the editor afterwards: they keep the old variables.

| Error | Meaning |
|---|---|
| `NETSDK1147` | The workload is missing: `dotnet workload install android` |
| `XA5300` | SDK or JDK not found: the variables are missing, or the terminal is older than them |
| `XA0010` | No phone or emulator connected, for `-t:Run` |
| `CS1574`, `CS1591` | XML comments are checked here too: a `cref` points to a member that was removed, or a comment is missing |
| The phone refuses the update | The APK was signed with another computer's debug key: uninstall first, which erases the progress |

## Build and verification

- With a phone connected: `dotnet build src/<Game>.Android -t:Run`. For an APK:
  `./scripts/publish.ps1 -Android`, which takes the `*-Signed.apk`; phones refuse the other one.
- Without the Android SDK, an agent can still compile the C# against `Mono.Android.dll` and the
  package's `MonoGame.Framework.dll`. Turn on `GenerateDocumentationFile`, or comment errors pass
  unseen. This is not a build: say that the APK was not generated.
- Test on a real phone: open, one match, "back" in the menu and in the match, a call or another app in
  the middle, close and reopen with the progress kept. Until then the release notes say "not tested on
  a phone yet".
