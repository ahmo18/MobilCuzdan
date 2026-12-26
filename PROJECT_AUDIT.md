# MobilCuzdan Project Audit

Audit date: 2026-12-26

This document distinguishes repository evidence from owner-reported manual testing and external deployment state.

## Versioning
- Android APK releases use one decimal place: `3.7`, `3.8`, etc.
- Windows/Python-only revisions use two decimal places after the APK base: `3.7.1`, `3.7.2`, etc.
- Android `versionCode` increases independently and must never be reused.
- Do not invent missing historical versions or relabel an APK without checking its embedded Gradle metadata.

## Android release labels evidenced in repository history
| APK label | Evidence / scope |
|---|---|
| 1.1 | Legacy release notes |
| 2.2 | Release notes and APK build commits |
| 2.3 | Wallet dashboard redesign |
| 2.4 | Account registration and wallet creation |
| 2.5 | RFID registration and wallet UI |
| 2.6 | Wallet UI redesign |
| 2.7 | Branded wallet background and launcher icon |
| 2.8 | Blue background and adaptive launcher icon |
| 3.0 | Profile/admin dashboard, transaction history and other app changes |
| 3.1 | Home-screen particle animation |
| 3.4 | Demo labels removed from public app text |
| 3.5 | Release text and branded APK publication |
| 3.6 | Auth UID-based roles and optional RFID |
| 3.7 | QR insufficient-balance status relay |

No verified APK release labels 2.9, 3.2 or 3.3 were found in the inspected repository history. Those gaps remain unused.

## Current Android build
- Version: `3.7`
- Version code: `38`
- Source change introducing the 3.7 QR status relay: `985a9f8c9ac3ffd0d441a7d5a1ec4691ea44cb9f`
- Earlier successful Actions build: [workflow run #120](https://github.com/ahmo18/MobilCuzdan/actions/runs/51836683030)
- Permanent APK Release: [v3.7](https://github.com/ahmo18/MobilCuzdan/releases/tag/v3.7) with asset `MobilCuzdan-v3.7.apk`.
- Successful permanent-release build: [workflow run #2](https://github.com/ahmo18/MobilCuzdan/actions/runs/51900392362).
- Temporary artifact IDs are listed in [APK_BUILD_ARCHIVE_INDEX.md](APK_BUILD_ARCHIVE_INDEX.md).

## Current Windows cashier
- Canonical source: `windows/MobilCuzdan_Kasa_EXE_Hazir.txt`
- Python source version: `3.7.1`
- EXE builder: `windows/MobilCuzdan_EXE_Olustur.bat`
- Vector logo source: `windows/MobilCuzdan_vektorel.svg`
- Windows ICO asset: `windows/MobilCuzdan_Vektor_Kaynakli.ico`
- Local config example: `windows/mobilcuzdan_config.example.json`
- Historical source and builder snapshots: `windows/archive/`

The canonical cashier source contains the `yetersiz_bakiye` QR state and user-facing insufficient-balance text. Personal emails are read from local configuration rather than committed source.

## Confirmed source-level changes
- Android QR approval is routed through backend endpoint `/qrOdemeOnayla`.
- Android QR approval uses the authenticated account token.
- HTTP 409 / `INSUFFICIENT_BALANCE` is relayed to the cashier-facing QR record as `yetersiz_bakiye`.
- Cashier UI recognizes `yetersiz_bakiye` and displays a clear failure message.
- QR payment history is associated with card UID for cashier and Android history.
- Legacy QR transactions are included in Android history.
- Transaction history sorting uses the full transaction date/time.
- Manager-side balance editing was removed from the Android app.
- Auth UID identifies the account; RFID UID identifies the physical card. RFID is optional for an Auth account.

## Manual testing status
The project owner reports that the project's manual tests have been completed. This audit records that report and does not repeat or independently witness device tests. Detailed test logs/results were not included with this audit update.

## Firebase and security files
- `firebase/firestore.rules.auth-rfid.example` is a redacted Auth/RFID template only.
- `firebase/archive/firestore.rules.pre-auth-rfid.example` preserves an earlier rules snapshot for reference. Neither template has been deployed to the live Firebase project by this repository update.
- `tools/Firebase_Kurulum_YOL_DEGISKENLI.py` is an optional migration helper. It was not run.
- Node.js and Python syntax checks are automated by `.github/workflows/project-checks.yml`; [run #1](https://github.com/ahmo18/MobilCuzdan/actions/runs/51900604919) completed successfully.
- Back up Firestore before using the migration helper. Review the rule template against live data and test before deployment.
- Local config and service-account credential patterns are ignored by Git. Never commit service-account JSON, private keys, tokens, passwords or live config.

## Historical source archive
Seven cashier snapshots from 2026-12-23 through 2026-12-25 and two historical BAT builders are preserved in `windows/archive/`. Actual email addresses and the embedded Firebase client API key were replaced with placeholders. The archive README records original file sizes and original SHA-256 values. Redacted archive files are for historical comparison and are not drop-in runnable builds.

## Remaining external verification
- The repository cannot prove that the deployed Render service currently runs the same commit as `backend/index.js`; this requires access to the Render deployment dashboard or its deployment metadata.
- The repository cannot prove that locally generated Windows EXE files are present on the owner's PC. The BAT source is included so the EXE can be rebuilt.
- Historical conversation retrieval surfaced selected summaries and saved files, not complete transcripts of every prior conversation.

## Archive references
- [APK build archive index](APK_BUILD_ARCHIVE_INDEX.md)
- [Historical Windows source archive](windows/archive/README.md)
- [Firebase setup and rules notes](firebase/README.md)
