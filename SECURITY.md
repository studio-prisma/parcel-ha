# Security Policy

This is the studio-prisma fork of [jmdevita/parcel-ha](https://github.com/jmdevita/parcel-ha). It publishes its own releases; this policy covers those.

## Supported Versions

Only the latest minor release receives security fixes. Older tags are archived, not maintained.

| Version | Supported |
|---|---|
| `1.9.x` | yes |
| everything older | no |

## Reporting a Vulnerability

Use **[GitHub Security Advisories](https://github.com/studio-prisma/parcel-ha/security/advisories/new)** — private by default. Do not open a public issue for a suspected vulnerability.

Include:

- affected version and Home Assistant version
- what an attacker gains, not only what misbehaves
- reproduction steps, ideally against a clean install

Expected response: an acknowledgement within 7 days, an assessment within 30. This is a spare-time project, not a vendor with an on-call rotation — that is the honest number, not a target.

If the issue also exists in the original integration, it is reported upstream as well once a fix is ready.

## In Scope

- the Parcel API key or account token leaking into logs, diagnostics, notifications, sensor attributes or the release archive
- the integration sending the API key or account token to any host other than the Parcel services it calls (`api.parcel.app`, `web.parcelapp.net`)
- action input (`add_parcel`, `edit_parcel`, `delete_parcel`) reaching a request in a way that changes its target or adds unintended parameters
- integration options accepting values that break the integration or Home Assistant on reload

## Out of Scope

- issues in Home Assistant itself or in the Parcel app and its API — report those to their maintainers
- anything requiring an already-compromised Home Assistant instance or admin account
- the beta edit and delete actions sending the account token to `web.parcelapp.net`; that is how the Parcel web interface works and is documented as beta
- data the Parcel API returns about your own deliveries being visible to users of your Home Assistant instance
- automated scanner output without a working proof of concept

## Handling of Secrets

No credentials belong in this repository — not in tests, not commented out, not in fixtures. A secret that reached a commit is rotated first and removed second. The history stays readable either way.

## Disclosure

Coordinated. A fix ships first, the advisory follows once a patched release is available. Reporters are credited unless they ask not to be.
