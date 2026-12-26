# MobilCuzdan 3.7

Android APK version 3.7 (versionCode 38).

## Highlights
- QR payment approval uses the authenticated account token and backend approval endpoint.
- Insufficient-balance responses (HTTP 409 / `INSUFFICIENT_BALANCE`) are relayed to the cashier as `yetersiz_bakiye`.
- QR payment history is associated with the physical card UID for cashier and wallet history.
- Legacy QR transactions are included in transaction history.
- Transaction history uses full date/time ordering.
- Manager-side balance editing was removed from the Android app.
- Auth UID and RFID UID are kept separate; RFID remains optional for an Auth account.

This is a software demonstration, not a production payment service.
