# Screenshot and video capture

Implementation details for `Rendering/FrameCapture.cs`. Read this when no base game
provides the file, or when changing it.

Every game ships with it, in Debug and Release builds. It reads the virtual screen, so
captures are always 1280x720, without letterbox bars, whatever the window size.

- **F2** saves a PNG to `Pictures/<Game title>/`. **F3** starts and stops an MP4 to
  `Videos/<Game title>/`. Names are `screenshot-yyyyMMdd-HHmmss.png` and
  `video-yyyyMMdd-HHmmss.mp4`, with `-2`, `-3`... for clashes in the same second. Fall back
  to the home folder when the special folder is empty (some Linux setups).
- `Rendering/FrameCapture.cs` holds `CaptureFiles` (pure folder and name logic, unit
  tested), `Screenshot` and `VideoRecorder`. The renderer exposes `CopyFrame(Color[])`
  (`GetData`) and `SaveFramePng(Stream)` (`SaveAsPng`) on its `RenderTarget2D`; call them
  after `EndFrame`, when the target is no longer bound. Request the screenshot in `Update`
  and take it in `Draw`.
- Video: pipe raw frames to an external `ffmpeg` on the `PATH` instead of writing an encoder.
  Arguments: `-f rawvideo -pix_fmt rgba -s 1280x720 -r 60 -i - -c:v libx264 -preset veryfast
  -crf 18 -pix_fmt yuv420p -movflags +faststart`. Reuse one `Color[]` buffer and write it
  with `MemoryMarshal.AsBytes`; a blocking write slows the game instead of dropping frames.
  Drain stderr with `BeginErrorReadLine` (an unread pipe can freeze ffmpeg) and keep its
  last line for `Trace`. Stopping closes stdin, waits up to 10 s and succeeds only with
  exit code 0. Dispose the recorder first in `UnloadContent`, so closing the game still
  finishes the file. Set `InactiveSleepTime` to zero while recording, or a background
  window drops frames and the video plays too fast.
- `TryStart` returns `Started`, `FfmpegNotFound` (a `Win32Exception` from `Process.Start`)
  or `Failed`. Capture errors never crash the game.
- Feedback: a blinking red dot while recording and a 2.5 s message at the bottom of the
  window (0.5 s fade, theme colors, text shrinks to fit), both drawn on the window after
  `EndFrame` so they never appear in captures. Messages say only what happened, without
  file names: keys `capture.screenshotSaved`, `capture.recordingStarted`,
  `capture.videoSaved`, `capture.ffmpegMissing` and `capture.failed` in every language.
- The video is silent: MonoGame does not expose the mixed audio. The how-to chapter says so,
  explains how to install ffmpeg (`winget install Gyan.FFmpeg` on Windows) and points to
  OBS Studio for trailers with sound.
