# Contributing

This is the studio-prisma fork of [jmdevita/parcel-ha](https://github.com/jmdevita/parcel-ha).
Changes that are useful for everyone are best proposed upstream as well.

## Issues

Open an [issue](https://github.com/studio-prisma/parcel-ha/issues) for bugs and
feature requests. Include the version of the integration, the Home Assistant
version and the steps to reproduce. Remove API keys, tracking numbers and
addresses from logs before you post them.

## Pull requests

- Branch from `main` and open the pull request against `main`.
- Keep a pull request to one topic.
- The pull request title follows [Conventional Commits](https://www.conventionalcommits.org/),
  for example `fix: handle an empty postcode`. A check validates the title.
- Add a line to the `[Unreleased]` section of `CHANGELOG.md` for changes users
  will notice.
- Actions in workflows are pinned to a full commit SHA with the version as a
  comment.

## Tests

```sh
pip install -r requirements.test.txt
pytest
```

New behaviour needs a test. The checks on the pull request have to pass before
it is merged.

## Commit style

Commit messages use the same Conventional Commits prefixes as the history:
`feat:`, `fix:`, `ci:`, `chore:`, `refactor:`, `test:`, `docs:`. Write the
subject in the imperative and in lower case.

## Security

Do not report vulnerabilities in a public issue. See [SECURITY.md](SECURITY.md).
