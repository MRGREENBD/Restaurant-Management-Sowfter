# RAISA Kitchen Management Pro

**English** | [বাংলা](README.bn.md)

**Android restaurant POS, kitchen operations, delivery accounting and staff communication.**

![Version](https://img.shields.io/badge/version-1.8.0--pro-17664f) ![Build](https://img.shields.io/badge/build-94-b99a58) ![Android](https://img.shields.io/badge/Android-8.0%2B-17664f) ![Status](https://img.shields.io/badge/status-release%20candidate-orange)

Maintainer: **Rakib · Parsonal Use Tools** (Bangladesh).

RAISA uses a main Android host with an SQLite database and authorized client devices on the restaurant network. It is designed for restaurant use, not general retail.

## Features

- Dining tables, pickup, delivery, kitchen order tickets and customer receipts.
- Category-based products, serving sizes, bulk price changes and customer search limited to three unique suggestions.
- Dynamic payment methods, order history, controlled cancellations/refunds and rider settlements.
- Individual user permissions, adaptive header navigation, Emerald Gold light/dark themes, English/Bengali UI and touch-border animation.
- RAISA Connect: text messages, voice notes, WebRTC call signaling, authorized direct intercom and consent-based remote speaker control.
- Menu and kitchen displays, customer queue display, compatible receipt printing, backup/restore and diagnostic tools.

Communication features require real-device validation. No active inventory or supermarket/barcode module. Recording a payment does not transfer funds through a payment gateway.

## Architecture

```mermaid
flowchart TD
    A[Admin / Host Android device] --> E[Authenticated server and order engine]
    E --> DB[(SQLite database)]
    N[Local Wi-Fi / LAN] <--> E
    N <--> M[Manager and cashier]
    N <--> W[Waiter and kitchen]
    N <--> R[Delivery rider]
    N <--> D[Menu / customer displays]
    E --> P[Receipt and KOT printing]
    E --> B[Backup and restore]
    E --> C[Communication signaling and messages]
```

See [architecture and workflows](docs/ARCHITECTURE_GITHUB.md) for payment, rider and communication diagrams.

## Latest update: v1.8.0

Adaptive header automatically arranges permitted buttons: 1, 2, 3, 2+2, 3+2, or 3+3. Dining and Active Orders appear side by side for a waiter with only those two pages. Classic header settings remain unchanged.

![Adaptive header screenshot](docs/screenshots/adaptive-header.png)

## Technical specifications

| Item | Value |
|---|---|
| Package | `com.raisakitchen.management` |
| Version / build | `1.8.0-pro` / 94 |
| Android | min SDK 26, compile/target SDK 35 |
| Build tools | JDK 17, Gradle 8.9, AGP 8.7.3 |
| Database / protocol | SQLite schema 6 / protocol 35 |
| LAN | TCP 8765, UDP 8766 discovery |
| Optional remote listener | TCP 18765, disabled by default |
| UI | Android Java + WebView HTML/CSS/JavaScript |

## Build locally (Linux / Android Studio)

Install JDK 17, Android SDK Platform 35 and SDK build tools. Set `ANDROID_HOME` to your SDK directory. From the repository root:

```bash
bash scripts/verify-source.sh
bash build-apk.sh
```

The bootstrap script downloads checksum-verified Gradle 8.9. A Gradle wrapper JAR is not bundled. Debug output: `app/build/outputs/apk/debug/app-debug.apk`.

For a signed release, use your existing private PKCS12 key with alias `raisa-release`. See [release signing](docs/GITHUB_UPLOAD_AND_SIGNING.md). The signing key is **not** included in this repository.

## GitHub Actions

Push this project to the `main` branch. Open **Actions → Android CI → Run workflow**. The workflow runs selected source regression tests and builds a debug APK and unsigned release AAB. Download artifacts only after a successful run. A debug APK is for testing; it is not a production-signed upgrade.

## Documentation

- [Upload to GitHub and sign releases](docs/GITHUB_UPLOAD_AND_SIGNING.md)
- [Architecture and workflows](docs/ARCHITECTURE_GITHUB.md)
- [v1.8.0 release notes](docs/RELEASE_1.8.0.md)
- [v1.8.0 test report](docs/GITHUB_V180_TEST_REPORT.txt)
- [Communication permissions](docs/RELEASE_1.7.9.md)
- [Voice notes and animation](docs/RELEASE_1.7.8.md)
- [Security policy](SECURITY.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Previous README](docs/README_PRE_GITHUB_1.8.0.md)

## Deployment and limitations

Source tests and mock/browser UI checks are not native Android certification. Full APK build, real-device voice and Bluetooth, background communication, physical printers and production financial reconciliation must be verified. Back up the host before upgrades; keep the same application signing key and update host and clients together. Prefer a private VPN for remote access. Do not expose the local listener directly to the internet.

## License and privacy

No open-source license has been selected. Start with a **private repository**. Review ownership, dependencies and source disclosures before making it public. Never commit signing keys, passwords, real restaurant data, customer details or backups. A valid signature or GitHub publication does not guarantee Google Play Protect approval.
