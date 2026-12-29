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
