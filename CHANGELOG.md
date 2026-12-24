# Changelog

Changes of this fork on top of [jmdevita/parcel-ha](https://github.com/jmdevita/parcel-ha).
Older versions are described in the [releases](https://github.com/studio-prisma/parcel-ha/releases).

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the version numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

Base: upstream v1.9.0 (0f4324a) plus the later commits up to 904cd2c

The version numbers of the fork and of upstream are independent: v1.9.0 of this
fork is not v1.9.0 of upstream.

### Added

- From upstream: dashboard card `custom:parcelapp-card`, which the integration
  serves and loads itself, optionally with a field for adding parcels. Parcels
  added there use the default language, push and postcode from the options.
- From upstream: sensor "Parcel Normalized Shipment Data" with event dates in
  ISO 8601, disabled by default.

### Changed

- From upstream: one parser reads all dates. `event_date` is now also filled in
  for events older than a week, and day and month are told apart per parcel.
- `postcode`, `email` and the default postcode now use upstream's final version
  of what this fork contributed. A blank `postcode` or `email` in the call counts
  as not set, so the default postcode applies.
- Workflows: every workflow now declares its token permissions, and write
  access is limited to the job that needs it. Checkouts no longer keep the
  token in the working copy. The release workflow reads the tag from an
  environment variable instead of pasting it into the script, and attaches the
  ZIP with `gh release upload` instead of the archived
  `actions/upload-release-asset`.

### Kept from this fork

- Options for the default language, the Parcel app push, success notifications
  and the parcels to show. Existing settings are kept as they are.

### Removed

- Upstream's "Agent QA" workflow is not carried over: it passes all repository
  secrets to a workflow outside this organisation.
- The "PR Labeler" workflow and its configuration: it ran on
  `pull_request_target` with a token that can write to pull requests.
