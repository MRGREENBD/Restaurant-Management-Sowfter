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

## Complete feature guide

### 1. Restaurant operations
- Dining table grid, minimal dining view, active order indicators, quick actions and bill requests; configurable service names and navigation visibility.
- Dining, Pickup and Delivery order creation, basket editing, order history, six-direction service transfers and permission-controlled cancellation. Existing orders retain their saved prices.
- Category-based menu, product variants (such as Quarter/Half/Full), whole-size-card quantity editor with keyboard input and configurable product availability. No active inventory deduction.
- Independent service handover profiles: readiness bypass, automatic ready on handover, full-payment requirement, completion visibility and confirmation; delivery direct drop-off and rider requirement controls. Physical fulfillment and financial settlement are distinct.
- Pickup and delivery bulk handover with confirmation and eligibility checks. Assigned delivery orders are excluded from general bulk handover.

### 2. Customers and delivery
- Phone-based customer book, saved addresses, customer management and merge-style import/export. Delivery opens menu first; checkout requires phone, with optional address. Suggestions begin at three digits; latest interface presents up to three distinct suggestions. Manual entry remains available.
- Configurable customer phone length and Bengali digit normalization. Pickup supports optional phone under its own workflow. Delivery charge editor remains in the basket.
- Rider assignment, presence/heartbeat, configurable capacity and automatic assignment, pickup/on-the-way/drop-off, address/cancellation requests, short-payment review and rider cash custody. Presence is request-based, not a guaranteed live GPS or background tracking service.
- Bulk settlement, rider/date/currency filters, cash summary, authorized delivery completion, advanced digital settlement and recorded transaction references. History uses short ST references and receiver display names; original IDs remain intact.

### 3. Billing and finance
- Cash, bKash and Card defaults; add other payment methods such as Nagad, Rocket or Bank Transfer. Enable, archive, rename, reorder, restrict by service or rider settlement and require transaction reference where configured.
- Partial/full payment, split payments, discounts, VAT, change, outstanding balance, controlled cancellation and refund workflows, historical payment snapshots and reconciliation. Payments are records of manually verified transactions, not automatic mobile/bank transfers.
- Product sales, sales totals, payment-method totals and order history. Historical refunds are not inferred as product quantities; no inventory-based profit/COGS claim.
- Financial and fulfillment states remain separate: a delivered unpaid order can still need settlement. Do not interpret physical completion as proof of payment.

### 4. Kitchen, printers and receipts
- Kitchen KOT, revision/cancellation/update/duplicate warnings, ready workflow, KOT search and kitchen monitor. Closed or handed-over orders leave the relevant active display according to status rules.
- K1/K3 kitchen designs, no prices on kitchen tickets, quantity/size/note rows, separate receipt and kitchen profiles.
- Five receipt designs, 58 mm/80 mm/A4 layouts, live preview, thermal font/raster controls, PDF output and compatible ESC/POS printing. Persistent print history, retry/expiry and authorized bulk cancellation of eligible queued jobs.
- Conditional WhatsApp receipt text sharing when a customer phone exists; PDF sharing is separate. Request Bill, Bill, Save PDF, Share PDF and Print have distinct actions.

### 5. Catalog, appearance and displays
- Category hierarchy, size-specific prices, global/selected bulk fixed or percentage price adjustments, preview and guarded undo of the most recent adjustment; versioned menu JSON import/export.
- Ten themes, Emerald Gold styling, English/Bangla, responsive order toolbars, seven order-list styles, classic/smart navigation, configurable active order actions per service and gold touch feedback with reduced-motion support.
- Display Studio with independently stored Kitchen, External and Menu profiles: themes, box styles, columns, font, radius, spacing, orientation, screen-awake, fullscreen and animation. Menu has read-only dedicated role, photo/price/header styles and independent page/attention timers. External customer queue exposes queue/type/status only, not customer or payment information.

### 6. Notifications and RAISA Connect
- Notification Studio, role-aware alerts, one-time event receipts, automatic bill/rider shortcuts, unread text/voice message bell, permission checks and cached/offline indicators. Admin kitchen-alert suppression remains in place.
- Private staff text messages; voice notes with record, stop, preview, pause/resume, discard, send and 1x/1.5x/2x playback. Recording limit: 30 seconds, 192 KiB raw / 256 KiB encoded; global encoded audio quota 12 MiB. No background recording or live-call recording.
- Normal voice call signaling, incoming/outgoing ringtone, ringback, vibration, device-dependent audio routes, direct push-to-talk intercom, call history and cleanup of ended/stale calls. PTT needs foreground opt-in; ordinary staff cannot initiate PTT.
- Remote speaker requires an accepted normal call and recipient's call-specific consent; local audio route changes revoke consent. No remote microphone control, no E2EE claim, no TURN relay or verified physical two-way audio guarantee.

#### Individual communication permissions (v1.7.9)
| Control | Purpose |
|---|---|
| Connect | Master access |
| Incoming voice calls | Receive normal calls |
| Outgoing voice calls | Initiate normal calls |
| Text send | Send messages |
| Voice note send | Send notes; also requires message permission |
| PTT receive | Receive authorized intercom |
| PTT send | Admin/Manager/Cashier ceiling |
| Remote speaker | Authorized role and recipient consent |
| Call history / older chat | Access history and older message paging/audio |

Global policy, role ceilings and individual grants all apply. Admin accounts cannot be restricted by this editor. Revocation is evaluated on subsequent server requests/sweeps, not instantly on disconnected clients.

### 7. Host administration and data safety
- One authoritative Android host; staff account management, role and individual permission controls, session list/revoke, pairing/discovery, pending operation queue and replay protection, reports and diagnostics.
- Host-only Backup & Restore Center: private full/settings snapshots, passphrase-encrypted portable exports, restore pre-check, history and scheduled backup options (off/6h/daily/weekly). Private local snapshots are not themselves encrypted portable exports.
- Four reset scopes: appearance, settings, business data and factory database. Password verification, safety snapshot and transactional guards apply; restore/reset revokes sessions. Resolve offline client queues before destructive operations.
- Optional TLS-pinned remote access is disabled by default; use private VPN where possible. No cloud-hosted multi-master or current Linux-client compatibility guarantee.

## Release history highlights

| Release | Main change |
|---|---|
| 1.5.7–1.6.1 | Digital menu, backup center, print queue and Display Studio |
| 1.6.3–1.6.4 | Service profiles, rider dispatch and menu-first delivery checkout |
| 1.6.5–1.6.7 | Notification Studio, bulk settlement and dynamic payment methods |
| 1.6.8–1.7.2 | Alert routing/deduplication, smart request shortcuts, readable settlement history |
| 1.7.3–1.7.7 | Financial search, RAISA Connect, intercom, audio routes and ringtone |
| 1.7.8 | Voice notes, unread bell integration, global gold press animation |
| 1.7.9 | Nine communication controls and automatic call cleanup |
| 1.8.0 | Smart Adaptive Header, balanced permitted navigation tiles |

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

## Source map and access model

| Area | Main implementation files (under `app/src/main/java/com/raisakitchen/management/`) |
|---|---|
| Host, storage and networking | `HostService.java`, `Engine.java`, `Store.java`, `Wire.java`, `Discovery.java`, `PairingQr.java` |
| Permissions and sessions | `RolePolicy.java`, `Access.java`, `Sessions154.java`, `SessionVault.java` |
| Orders and catalog | `OrderFlow.java`, `OrderInput162.java`, `Catalog157.java`, `CatalogOps.java`, `Variants.java` |
| Billing and settlement | `PaymentMath.java`, `Payment167.java`, `Financial173.java`, `FinancialMath173.java`, `Settlement166.java`, `Settlement167.java`, `DriverOps.java` |
| Kitchen and printing | `KotRevision.java`, `KitchenRows151.java`, `PrinterTransport.java`, `PrintHistory.java`, `ReceiptPdf.java`, `WhatsAppReceipt.java` |
| Communication | `Communication176.java`, `Voice174.java`, `VoiceSession174.java`, `VoiceAudio174.java` |
| Backup and remote access | `BackupCrypto162.java`, `Backup159.java`, `RemoteAccess.java`, `RemotePolicy.java` |
| Frontend | `app/src/main/assets/app.js`, `style.css`, `index.html` (outside Java directory) |

Admin controls staff accounts and grants. Manager and Cashier have operational permissions subject to role ceilings and individual settings. Waiter defaults exclude payment, close, pickup and delivery, but some capabilities can be explicitly granted; do not treat defaults as immutable restrictions. Kitchen and Driver have restricted operational roles. Menu Display and customer-facing display modes are separate from normal staff workflows. Communication permissions also depend on global settings, role ceilings and individual grants; direct intercom requires device opt-in, and remote speaker requires recipient consent.

The latest checkout flow uses mandatory delivery phone, optional visible address and ranked customer suggestions. WhatsApp receipt sharing is conditional on a customer phone; direct text sharing and PDF sharing are distinct actions. Active inventory is retired, and legacy records may remain for compatibility.

## Build from source

Extract the source ZIP, enter the project root containing `app/` and `build-apk.sh`, and install JDK 17 and Android SDK Platform 35 with the required build tools.

```bash
export ANDROID_HOME="$HOME/Android/Sdk"
bash scripts/verify-source.sh
bash build-apk.sh
```

Expected debug APK: `app/build/outputs/apk/debug/app-debug.apk`. For Termux, use a working ARM-compatible Android toolchain instead of desktop SDK binaries.

### GitHub Actions

Extract and upload the actual source tree (including hidden `.github/` files), not just the ZIP, if you want CI to operate. The supplied `.github/workflows/android-ci.yml` runs on pushes and pull requests to `main`, or manually. Open **Actions → Android CI → Run workflow** and download artifacts after a successful run. A debug APK or unsigned AAB is not a production-signed update.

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

The exact source archive `RAISA_Android_1.8.0_Adaptive_Header_RC.zip` was retrieved and checked on 14 December 2026.

| Check | Result |
|---|---|
| ZIP integrity | PASS |
| `bash scripts/verify-source.sh` | PASS (exit 0) |
| Java syntax | 87 files parsed; not full Android typechecking |
| JavaScript syntax | PASS |
| SQLite schema, migration, rollback and queue tests | PASS |
| Payment, receipts, catalog, permissions and communication regression suite | PASS |
| `python3 tests/ui_v180_adaptive_header.py` | PASS: 120 layout checks, 64 visibility subsets, 54 role/mode/fold checks and navigation/focus tests |
| Native APK build | BLOCKED: Android SDK Platform 35 missing in verification environment |
| Uploaded APK signature, runtime and physical devices | Not independently verified |

The selected suite uses JVM boundary doubles, desktop SQLite and Chromium with a mock Native bridge. It does not execute all 166 entries in the tests directory or prove every code path correct.

Source SHA-256:

```text
3779888c152deb1029add44090f36de53907cc328d303779e0ed1b02c5b23d16
```

Known documentation discrepancy: the original README technical table says 1.7.4 / 88; `app/build.gradle` confirms 1.8.0-pro / 94. The existing CI artifact labels still say `RAISA-1.6.2-*`; these are naming leftovers, not the actual build version. Rename the artifact labels in `.github/workflows/android-ci.yml` separately if desired. This documentation update does not modify application code or CI.

Before upgrading: finish pending sync, create and verify a backup, keep the original application signing key and update host and clients together. Do not uninstall or clear production data to solve a signature mismatch. Test printers, voice/audio, synchronization, payment reconciliation and restore on spare devices.

## Security and licensing

Keep signing keys, passwords, customer data, database backups and local configuration out of Git. Use a private repository until the code and dependencies have been reviewed. No open-source license is assumed. Prefer private VPN access for remote use rather than exposing the host listener to the public internet. Report issues through the repository without including sensitive data.

---
<div align="center">

**RAISA Kitchen Management Pro · Built for restaurant operations**

</div>

> Documentation revision: expanded from the exact v1.8.0 source archive, its bundled release history and previous project discussions. ZIP integrity and version metadata rechecked; previous test results are retained as historical evidence, not a fresh full regression run.
