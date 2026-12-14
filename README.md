<div align="center">

# RAISA Kitchen Management Pro

**Restaurant POS • Kitchen Operations • Delivery • Staff Communication**

![Version](https://img.shields.io/badge/Version-1.8.0--pro-17664f?style=for-the-badge)
![Build](https://img.shields.io/badge/Build-94-b99a58?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-8.0%2B-17664f?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Release_Candidate-orange?style=for-the-badge)

**English** | [বাংলা](README.bn.md)

Maintained by **Rakib · Parsonal Use Tools**

</div>

## Overview

RAISA is a restaurant-focused Android management system. One APK supports an authoritative host and authorized client devices connected over the restaurant network. It brings order management, kitchen tickets, billing, delivery settlement, displays and staff communication into a unified Emerald Gold interface.

## Download and installation

Open the repository's **Releases** section or locate the APK uploaded by the maintainer: `RAISA_Android_1.8.0_Adaptive_Header_RC.apk`. The source ZIP is intended for development and rebuilding, not direct installation. Verify the APK signature and obtain it from a trusted maintainer before installing. Android 8.0 or later is required.

1. Install the APK on the main Android tablet or phone and the required staff devices.
2. Configure one device as the host and create authorized staff accounts.
3. Connect the other devices to the same Wi-Fi; discover or pair with the host using the available pairing controls.
4. Sign in with the assigned role, configure menu, tables, payment methods and compatible printers.
5. Test an order, kitchen ticket, payment, receipt and backup before live use.

## Features

| Module | Capabilities |
|---|---|
| Dining | Table orders, active orders, queue and kitchen workflow |
| Pickup & delivery | Customer lookup, service-specific checkout, rider operations |
| Menu | Categories, product sizes, quantity editing and bulk price changes |
| Billing | Configurable payment methods, receipts, history, controlled cancellation/refunds |
| Delivery accounts | Rider settlement and reconciliation |
| Displays | Kitchen, menu and customer queue displays |
| RAISA Connect | Text, voice notes, WebRTC signaling, authorized intercom and consent-based remote speaker controls |
| Administration | Individual permissions, settings, reports, backup/restore and diagnostics |
| Interface | Emerald Gold light/dark, English/Bangla, adaptive navigation and touch animations |

Payment recording does not itself transfer money through a payment gateway. Active inventory, supermarket and barcode modules are not included in this release.

## System architecture

```mermaid
flowchart TD
    A[Admin / Host Android] --> H[Host service and order engine]
    W[Waiter] --> N[Local Wi-Fi / LAN]
    M[Manager / Cashier] --> N
    K[Kitchen / Displays] <--> N
    R[Rider] <--> N
    N <-->|TCP 8765| H
    H <--> DB[(SQLite schema 6)]
    H --> P[KOT and receipt printing]
    H --> B[Reports and backup]
    H <--> C[RAISA Connect signaling]
```

## Restaurant order workflow

```mermaid
flowchart TD
    A[Sign in] --> B{Authorized service}
    B --> D[Dining table]
    B --> P[Pickup]
    B --> L[Delivery]
    D --> O[Select products and quantities]
    P --> O
    L --> O
    O --> S[Submit order to host]
    S --> K[Kitchen ticket / preparation]
    S --> F[Authorized checkout]
    K --> R[Ready / serve or dispatch]
    R --> F
    F --> Q{Payment state}
    Q -->|Unpaid or partial| U[Outstanding balance / follow-up]
    U --> F
    Q -->|Settled| T[Receipt and history]
    T --> X[Reports / reconciliation]
```

Checkout may occur before preparation is complete where permitted; this diagram summarizes typical operations, not a strict state machine.

## Delivery and settlement

```mermaid
flowchart LR
    A[Delivery order] --> B[Assign rider]
    B --> C[Dispatch / delivery]
    C --> D[Record payment or outstanding amount]
    D --> E[Authorized settlement]
    E --> F[Reconciliation and reports]
```

## Permissions and communication

```mermaid
flowchart TD
    A[Admin assigns roles and individual grants] --> B[Staff signs in]
    B --> C[Host validates permissions]
    C --> D[Allowed navigation and actions]
    C --> E[Authorized communication]
    E --> F[Text / voice notes]
    E --> G[Call signaling / intercom]
    G --> H[Consent and device permissions where required]
```

## What's new in v1.8.0

Smart/Minimal Header automatically arranges the visible permitted navigation tiles into balanced rows of up to three. Classic Header keeps its existing configured layout. Automatic, Manual and Semi collapse modes remain available.

| Visible tiles | Layout |
|---:|:---|
| 0 | Hidden |
| 1 | 1 |
| 2 | 2 |
| 3 | 3 |
| 4 | 2 + 2 |
| 5 | 3 + 2 |
| 6 | 3 + 3 |

For example, a waiter permitted only Dining and Active Orders sees those two tiles side by side. Existing tile order, badges and individual permissions are retained.

## Technical specifications

| Item | Value |
|---|---|
| Application ID | `com.raisakitchen.management` |
| Version / code | `1.8.0-pro` / `94` |
| SDK | min 26; compile/target 35 |
| Build | JDK 17, Gradle 8.9, AGP 8.7.3 |
| UI | Java + Android WebView (HTML/CSS/JS) |
| Database / protocol | SQLite schema 6 / protocol 35 |
| LAN | TCP 8765; UDP 8766 discovery |
| Optional remote listener | TCP 18765; disabled by default |

## Build from source

Extract the source ZIP, enter the project root containing `app/` and `build-apk.sh`, and install JDK 17 and Android SDK Platform 35 with the required build tools.

```bash
export ANDROID_HOME="$HOME/Android/Sdk"
bash scripts/verify-source.sh
bash build-apk.sh
```

Expected debug APK: `app/build/outputs/apk/debug/app-debug.apk`. For Termux, use a working ARM-compatible Android toolchain instead of desktop SDK binaries.

### GitHub Actions

Extract and upload the actual source tree (including hidden `.github/` files), not just the ZIP, if you want CI to operate. If the supplied Android CI workflow is included, open **Actions → Android CI → Run workflow** and download artifacts after a successful run. A debug APK or unsigned AAB is not a production-signed update.

```mermaid
flowchart LR
    A[Source tree] --> B[GitHub repository]
    B --> C[Android CI workflow]
    C --> D[Source tests]
    D --> E[Build APK / AAB]
    E --> F[Artifacts]
    F --> G[Device testing and release signing]
```

## Verification and safe deployment

Previous project reports document 120 adaptive-header checks, 64 visibility subsets and 54 role/mode/fold checks, plus source regression tests. These are source/mock/browser results, not certification of the uploaded binary. Native build and real-device behavior have not been independently verified in this README update.

Before upgrading: finish pending sync, create and verify a backup, keep the original application signing key and update host and clients together. Do not uninstall or clear production data to solve a signature mismatch. Test printers, voice/audio, synchronization, payment reconciliation and restore on spare devices.

## Security and licensing

Keep signing keys, passwords, customer data, database backups and local configuration out of Git. Use a private repository until the code and dependencies have been reviewed. No open-source license is assumed. Prefer private VPN access for remote use rather than exposing the host listener to the public internet. Report issues through the repository without including sensitive data.

---
<div align="center">

**RAISA Kitchen Management Pro · Built for restaurant operations**

</div>
