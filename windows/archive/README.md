# Historical Windows cashier archive

These files preserve selected historical snapshots found in the project Library. They are not the active build inputs. The canonical current source remains `../MobilCuzdan_Kasa_EXE_Hazir.txt` and the active builder remains `../MobilCuzdan_EXE_Olustur.bat`.

## Source snapshots

| Snapshot | Original file | Original size | Original SHA-256 |
|---|---|---:|---|
| 2026-12-23 15:49 UTC | MobilCuzdan_Kasa_duzenlenmis_QR_gecmis_tema.txt | 135,155 B | `0f0c9351344aacc36bfbcfa0eee0fa027dbf1a27bcb1eeb919b6436d0536503a` |
| 2026-12-23 15:57 UTC | MobilCuzdan_Kasa_tema_buton_duzeltilmis.txt | 136,338 B | `15fc44f9502e455ad35c04ae2a872364febc47148cda8bbb04dd13982cc9b0da` |
| 2026-12-24 01:49 UTC | MobilCuzdan_Kasa_EXE_Hazir.txt | 138,626 B | `94735efa4b59b6622dabc0d0505740c5a3de13207634168add5f899303eab610` |
| 2026-12-25 16:23 UTC | MobilCuzdan_Kasa_EXE_Hazir(1).txt | 141,086 B | `7c7f61209bd6901c363d2627fcdb6ae641ec7b5c1dcd74b1c5f4695726d89e6f` |
| 2026-12-25 16:28 UTC | MobilCuzdan_Kasa_EXE_Hazir(2).txt | 140,912 B | `f09473625c8292c1eb16c0178a7810013edc4f481940e13a90f50a019f07d7e2` |
| 2026-12-25 17:46 UTC | MobilCuzdan_Kasa_AUTH_RFID.txt | 145,498 B | `6548b3de10dbc28acfc89e0d3fa42142998dc2cfe8c081fe0d4089b75f5fa0ad` |
| 2026-12-25 19:34 UTC | MobilCuzdan_Kasa_Yetersiz_Bakiye.txt | 145,622 B | `6cde7de50a767d7254f6db099a3c029966f0e1f2cce843dbf128b275101b4f98` |

## Builder snapshots

- `2026-12-24_0149_exe-builder.bat`: earlier builder that expected the old ICO filename.
- `2026-12-25_1704_exe-builder.bat`: later staged builder with temporary build directories and safer replacement of the existing EXE.

## Redactions and usage

Historical code was copied from saved project files, but actual email addresses and the embedded Firebase client API key were replaced with placeholders before publication. These redacted historical snapshots are for review and comparison only; they are not guaranteed to run without restoring each snapshot's original configuration. Do not copy them over the current source.

The stored SHA-256 values refer to the original saved files before redaction. They will not match the redacted archive copies.

The archive does not contain a Firebase service-account private key. Never commit service-account JSON, private keys, local configuration, or credentials.
