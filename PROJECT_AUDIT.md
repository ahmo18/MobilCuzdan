# MobilCuzdan Project Audit

Audit date: 2026-12-25

This audit separates verified repository facts from work that still needs a device or deployment test. It does not claim that all approximately 70 prior ChatGPT conversations were available as full transcripts.

## Versioning convention

- Android APK release labels use one decimal place: `3.7`, `3.8`, etc.
- Windows/Python-only revisions between APK releases use two decimal places after the APK base: `3.7.1`, `3.7.2`, etc.
- Android `versionCode` increases independently and must never be reused.
- Never invent a missing historical version or relabel an APK without checking its embedded Gradle/version metadata.

## Android release labels evidenced in repository history

| APK label | Evidence / scope |
|---|---|
| 1.1 | Legacy release notes present in repository |
| 2.2 | Release notes and APK build commits |
| 2.3 | Wallet dashboard redesign |
| 2.4 | Account registration and wallet creation |
| 2.5 | RFID registration and wallet UI |
| 2.6 | Wallet UI redesign |
| 2.7 | Branded wallet background and launcher icon |
| 2.8 | Blue background and adaptive launcher icon |
| 3.0 | Profile/admin dashboard, transaction history, transfers and donation changes |
| 3.1 | Home-screen particle animation |
| 3.4 | Demo labels removed from public app text |
| 3.5 | Release text and branded APK publication |
| 3.6 | Auth UID-based roles and optional RFID |
| 3.7 | QR insufficient-balance status relay |

No verified APK release labels 2.9, 3.2, or 3.3 were found in the inspected repository commit history. These gaps remain intentionally unused.

## Current Android build

- Version: `3.7`
- Version code: `38`
- APK source commit: `985a9f8c9ac3ffd0d441a7d5a1ec4691ea44cb9f`
- Successful workflow run: [#120](https://github.com/ahmo18/MobilCuzdan/actions/runs/51836683030)
- Artifact ID: `17867702997`
- Artifact name: `MobilCuzdan-APK`

## Current Windows cashier source

The repository currently contains:
- `windows/MobilCuzdan_Kasa_EXE_Hazir.txt` - complete cashier Python source, assigned Python-only revision `3.7.1`
- `windows/MobilCuzdan_EXE_Olustur.bat` - Windows EXE build script
- `windows/MobilCuzdan_vektorel.svg` - vector icon source
- `windows/mobilcuzdan_config.example.json` - placeholder local configuration
- `windows/README.md` - build instructions

The private local configuration file is ignored by Git. The cashier source must not embed personal account emails or other private deployment settings in this public repository. The optional binary ICO is not currently included; the BAT is designed to build without it.

## Confirmed Android/backend changes

- QR payment approval is routed through the Render backend endpoint `/qrOdemeOnayla`.
- Android QR approval uses the authenticated account token.
- QR payment history is associated with card UID for cashier and Android history.
- Legacy QR transactions are included in Android history.
- Transaction history sorting uses the full transaction date/time.
- Manager-side balance editing was removed from the Android app.
- HTTP 409 / `INSUFFICIENT_BALANCE` is relayed to the cashier-facing QR record as `yetersiz_bakiye`.

## Remaining work / tests

1. Test a successful QR payment on a real Android device.
2. Test insufficient-balance QR payment and verify the cashier displays the correct message.
3. Test QR cancellation and expiry, and verify the cashier state/message for each.
4. Build and launch the Windows cashier EXE on the target Windows machine.
5. Verify cashier UI on the actual machine: theme contrast, payment-button layout, QR transaction history, and cashier-role label.
6. Confirm the deployed Render backend matches the repository's current backend source.
7. Compare older Python source snapshots from conversation/library history and assign `3.x.1`, `3.x.2` revisions only when their order and contents are established.
8. Create permanent GitHub Releases for selected verified APKs if long-term binary preservation is required. Actions artifacts expire; the archive index is not a substitute for Releases.

## Build archive

See [APK_BUILD_ARCHIVE_INDEX.md](APK_BUILD_ARCHIVE_INDEX.md) for the artifact IDs and associated commit/workflow IDs returned by GitHub Actions.

## Scope and limitations

Conversation retrieval surfaced selected summaries and files, not complete transcripts of all approximately 70 chats. Repository commit history and available artifacts were inspected, but a complete historical source-by-source comparison is still outstanding. The artifact index records build artifacts, not guaranteed embedded APK version labels.
