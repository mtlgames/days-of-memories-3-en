# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `setup.md` §Emulators: scripted GUI keyboard test on Windows: `SetForegroundWindow` is refused unless an Alt press is held around it, and that Alt opens the emulator's menu (send Esc after it). Check `GetForegroundWindow` before each key, hold keys ~500 ms with real scan codes, and test on a static screen, not a movie: this game ignored one press during its attract movie.
