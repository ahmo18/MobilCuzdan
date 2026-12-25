# MobilCuzdan Project Audit

Audit date: 2026-12-25

This document records only items verified from the current GitHub repository, available build records, and retrieved project files. It is not a claim that all 70 prior ChatGPT conversations were fully available or reviewed.

## Versioning rule

- Android APK releases use exactly one decimal place: `3.7`, `3.8`, etc.
- Windows/Python cashier-only revisions use a third component: `3.7.1`, `3.7.2`, etc. These do not increment the Android APK version.
- Android `versionCode` must continue increasing independently. The verified 3.7 APK uses `versionCode = 38` and `versionName = "3.7"`.
- Do not invent missing release numbers or retroactively relabel an APK without checking its actual embedded version.

## Android versions found in repository history

The following release labels are evidenced by commit messages and release/build changes:

| Version | Evidence |
|---|---|
| 2.2 | Release notes and APK build commits on 2026-12-18 |
| 2.3 | Wallet dashboard redesign commit |
| 2.4 | Account registration release commit |
| 2.5 | RFID registration and wallet UI update |
| 2.6 | Wallet UI redesign |
| 2.7 | Branded wallet background and launcher icon |
| 2.8 | Blue background and adaptive launcher icon |
| 3.0 | Profile/admin dashboard, transaction history, transfer and donation changes |
| 3.1 | Home-screen particle animation |
| 3.4 | Demo labels removed from public app text |
| 3.5 | Release text and branded APK publication |
| 3.6 | Auth UID roles and optional RFID |
| 3.7 | QR insufficient-balance status relay |

No confirmed APK release labelled 2.9, 3.2, or 3.3 was found in the inspected commit history. These gaps are intentionally left unassigned.

## Current verified Android build

- Version: 3.7
- Version code: 38
- Git commit: `985a9f8c9ac3ffd0d441a7d5a1ec4691ea44cb9f`
- GitHub Actions run: [#120](https://github.com/ahmo18/MobilCuzdan/actions/runs/51836683030)
- Result: successful
- Artifact: `MobilCuzdan-APK` (artifact ID `17867702997`)

## Confirmed Android/backend work

- QR payment confirmation uses the Render backend endpoint `/qrOdemeOnayla`.
- The Android client sends the Firebase authentication token for QR approval.
- QR history was linked to the card UID, and legacy QR transactions were included in Android history.
- Transaction history sorting was changed to use the full transaction date/time.
- Manager-side balance editing was removed from the Android app.
- HTTP 409 / `INSUFFICIENT_BALANCE` is relayed to the cashier-facing QR record as `yetersiz_bakiye`, with a user-facing insufficient-balance message.

## Windows cashier status

- The latest retrieved cashier source is the 3,935-line `MobilCuzdan_Kasa_Yetersiz_Bakiye.txt` snapshot and includes the `yetersiz_bakiye` QR status.
- Proposed Python-only version for this snapshot: **3.7.1**.
- The current public repository does not yet contain the complete Windows cashier source, its EXE build BAT, or its external ICO asset.
- The latest retrieved BAT preserves `dist` and only removes `build` and the old `.spec` file. It uses a temporary build directory and the external `MobilCuzdan_Vektor_Kaynakli.ico`.
- The Windows EXE build has not been verified on the target Windows machine in the available history.

## Outstanding verification

1. Run a real-device QR payment test, including successful payment, cancellation/expiry, and insufficient balance.
2. Confirm the currently deployed Render backend matches the repository's latest backend source.
3. Build and launch the Windows cashier EXE on the target Windows machine.
4. Confirm the cashier UI changes on the actual machine: theme contrast, payment-button layout, QR transaction history, and the cashier-role label.
5. Recover and compare earlier Python snapshots before assigning historical third-component versions to them.

## Public-repository privacy

The retrieved Windows source contains personal email addresses used for cashier/admin role checks. Those addresses must not be copied into this public repository. The public source should load them from a local, untracked configuration file, with only a placeholder example committed. Firebase client API keys are not equivalent to service-account private keys, but Firebase API restrictions and Firestore security rules still need to be checked separately.

## Scope limitation

The available conversation-retrieval results surfaced selected summaries and files, not complete transcripts of all approximately 70 chats. This audit therefore separates verified facts from items that still need historical comparison.