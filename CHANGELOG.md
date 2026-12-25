# Changelog

## Unreleased

- The modem gateway gives an audio stream slot only to an authenticated client,
  so an unpaired LAN device can no longer block call audio.
- A client that sends its request very slowly is disconnected after 8 seconds.
- A status request during dialing no longer clears the dialed number.
- Fixed SMS from alphanumeric senders (banks, operators, services) in the
  Linux USB/AT tool: sender, time, and text were decoded from the wrong offset.
- One truncated SMS PDU no longer aborts reading of the whole message list.
- `ufi_sms.py delete` no longer changes where new messages are stored.
- Tablet setup no longer fails on Android 8-12, which has no
  `POST_NOTIFICATIONS` permission.
- The desktop conversation view keeps its scroll position between polls.
- The Telegram forwarder no longer skips messages when more than 200 arrived
  since its last scan.
- Removed superseded diploma render folders; `rendered-final` stays.
- Added an auto-detecting `./setup.sh` flow, dry-run planning, desktop-only
  setup, and private pairing-file export for additional computers.
- Reworked the desktop first run into a guided Connection screen, added native
  Linux/Windows `.ufi-phone` file handling, and simplified the core visual
  hierarchy and connection states.
- Added actionable Android not-paired/offline cards and a quieter readiness
  status while keeping detailed radio recovery information in Connection.
- Replaced plaintext LAN token transmission with nonce-based, command-bound
  HMAC authentication, connection limits, and protocol compatibility checks.
- Added bounded SMS/archive/retry storage, duplicate-send suppression, safer
  radio recovery, strict hardware gates, signing-key checks, and service
  sandboxing.
- Hardened CI and tagged releases with immutable action pins, dependency pins,
  privileged-source compilation, repository guards, signed-AAB enforcement,
  and release checksums.
- Added a ranked risk register and pre-deployment acceptance checklist.

## 0.5.0 — 2026-09-24

- Added a responsive landscape keypad and tablet-width Calls layout.
- Removed carrier-specific Ucell wording from the reusable client UI.
- Replaced number-derived avatars with familiar phone and message icons.
- Reduced healthy SMS sync noise and simplified the compose action.
- Added the redacted device doctor, tested hardware profile, and guarded
  one-command installer.
- Added a full Linux/Windows desktop client for calls, SMS, and local history.
- Added portable Linux, interactive user-installer, and Debian packages with
  an optional desktop launch icon.
- Added API 36 Android App Bundle builds and multi-platform release automation.
- Added Google Play submission materials, an Apple platform roadmap, and a
  sourced Uzbekistan operator compatibility report.

The modem gateway remains version 0.5.0; the tablet companion is now 0.5.0.
