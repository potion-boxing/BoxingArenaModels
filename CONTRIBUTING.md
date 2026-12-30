# Commit messages

Enable the commit check once in each clone.

```sh
git config --local core.hooksPath .githooks
```

Write the subject in English as an imperative, using `type(scope): description`.

- `docs(release): clarify how to install the Koikatsu maps`
- `fix(ropes): keep the corner posts fixed during a drag`

Choose `feat`, `fix`, `perf`, `refactor`, `art`, `ui`, `audio`, `test`, `docs`, `chore` or `release`.
Use a lowercase scope such as `koikatsu` or `training-room`. Use the same format for merges and reverts.

The hook checks the title format. Review the wording before you commit.

## Source checks

Run these checks from the repository root with Python 3.9+, Ruff, the .NET SDK and PowerShell 7 on PATH.

```sh
python Common/Tools/check_quality.py
```

Stage new source files first. The command checks Python syntax, lint rules and formatting, C# whitespace and PowerShell syntax for files listed in Git. To parse the generated DAZ scripts too, install Node.js and append `--daz Games/DAZStudio/Builds/SkylineBoxing-DAZStudio-Show.zip`.

After a runtime change, rebuild the affected packages and run their game-specific checks. Compare archive entries, map geometry and embedded credits with the previous build. Record host tests separately from editor and simulated checks.
