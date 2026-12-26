# Firebase setup and rules

This folder contains reference templates only. Nothing here has been deployed to the live Firebase project by this commit.

## Firestore rules

`firestore.rules.auth-rfid.example` is the saved Auth UID + RFID UID ruleset. The older `archive/firestore.rules.pre-auth-rfid.example` is retained only for historical comparison. Before deploying it:

1. Back up the currently deployed Firestore rules.
2. Replace `TOP_MANAGER_EMAIL_CONFIGURE_LOCALLY` and `CASHIER_EMAIL_CONFIGURE_LOCALLY` with the appropriate account emails, or remove the email checks and rely on UID-based roles.
3. Review every collection and field against the current Android app, cashier app, backend and Firebase data.
4. Test in the Firebase Rules Playground / Emulator before publishing.

Do not deploy this file blindly. It is a historical project template, not proof that it matches every live collection or current production permission.

## Optional Auth/RFID migration helper

The optional migration script is `../tools/Firebase_Kurulum_YOL_DEGISKENLI.py`.

- Install `firebase-admin` and provide a service-account JSON file locally.
- Set `PROJECT_ID` in the script.
- Back up Firestore and Firebase Authentication configuration before running it.
- Review the script first. It writes Auth profile, card and role documents using merge writes.
- The script was not run by this repository update.

Never commit service-account JSON, private keys, access tokens or local configuration files.
