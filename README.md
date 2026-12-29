# MobilCuzdan

MobilCuzdan is a cloud-connected Android wallet and companion Windows cashier application.

## Current versions
- Android APK: **3.9** (versionCode **40**)
- Windows cashier source: **3.7.1**
- Build history: [GitHub Actions](https://github.com/ahmo18/MobilCuzdan/actions)
- Permanent APK downloads: [Releases](https://github.com/ahmo18/MobilCuzdan/releases)

## Main components
- `app/` and `MobilCuzdan_GitHub_Projesi_API_Hazir_JVM17.zip`: Android source package used by the build.
- `patch_update.py`: maintained Android source updates applied before Gradle builds.
- `backend/`: QR payment API source.
- `windows/`: Windows cashier source, EXE builder, local config example and historical source archive.
- `firebase/`: Firestore rules template and deployment cautions.
- `tools/Firebase_Kurulum_YOL_DEGISKENLI.py`: optional Auth/RFID migration helper.

## Identity model
Firebase Authentication UID identifies an account. RFID UID identifies a physical card. An account may exist without a card, and an RFID-only card may exist without an Auth account. Cashier and manager roles are tied to Auth UID, not RFID UID.

## QR payment flow
The Android app requests QR approval through the backend. The backend reports insufficient balance with HTTP 409 / `INSUFFICIENT_BALANCE`; Android relays this to the cashier QR record as `yetersiz_bakiye`, which the Windows cashier displays as a clear failure message.

## Build the Android APK
Pushes to `main` build the APK and publish a temporary `MobilCuzdan-APK` Actions artifact. The release workflow can publish the current version as a permanent GitHub Release. Actions artifacts expire; Releases are the long-term download location.

## Build the Windows cashier
See [windows/README.md](windows/README.md). The local `windows/mobilcuzdan_config.json` must be created from the example and is intentionally ignored by Git.

## Database and security files
The Firestore rules and migration script are reference materials, not automatically deployed configuration. Read [firebase/README.md](firebase/README.md) before using them. Back up the database and review rules before any deployment or migration.

## Historical records
- [Project audit](PROJECT_AUDIT.md)
- [APK build artifact index](APK_BUILD_ARCHIVE_INDEX.md)
- [Historical Windows cashier source archive](windows/archive/README.md)

## Security and scope
Never commit service-account JSON, private keys, access tokens, passwords, or real local config. Client-side service configuration is not equivalent to a service-account credential, but Firestore Security Rules and backend authorization must still enforce access control.

This project is a software demonstration. Do not use it to process real money or sensitive production data without separate security review, production hardening and appropriate operational controls.


## Releases

All verified historical Android APK builds and Windows cashier Python source versions are being organized as GitHub Release drafts. Review and publish them from the [Releases page](https://github.com/ahmo18/MobilCuzdan/releases).
