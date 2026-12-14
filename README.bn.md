<div align="center">

# RAISA Kitchen Management Pro

**রেস্টুরেন্ট POS • কিচেন ম্যানেজমেন্ট • ডেলিভারি • স্টাফ যোগাযোগ**

![Version](https://img.shields.io/badge/Version-1.8.0--pro-17664f?style=for-the-badge)
![Build](https://img.shields.io/badge/Build-94-b99a58?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-8.0%2B-17664f?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Release_Candidate-orange?style=for-the-badge)

[English](README.md) | **বাংলা**

রক্ষণাবেক্ষণকারী: **Rakib · Parsonal Use Tools**

</div>

## পরিচিতি

RAISA একটি রেস্টুরেন্ট পরিচালনা সফটওয়্যার। একই Android APK দিয়ে প্রধান হোস্ট ও অনুমোদিত ক্লায়েন্ট ডিভাইস পরিচালনা করা যায়। স্থানীয় Wi-Fi নেটওয়ার্কে অর্ডার, রান্নাঘর, বিল, ডেলিভারি, ডিসপ্লে ও কর্মীদের যোগাযোগ একসঙ্গে পরিচালিত হয়।

## ইনস্টলেশন

GitHub Releases অথবা রিপোজিটরিতে `RAISA_Android_1.8.0_Adaptive_Header_RC.apk` খুঁজুন। বিশ্বস্ত উৎস ও APK signature যাচাই করে Android 8.0 বা পরবর্তী সংস্করণে ইনস্টল করুন। ZIP ফাইলটি সোর্স কোড, সরাসরি ইনস্টল করার জন্য নয়।

1. প্রধান ট্যাবলেট ও কর্মীদের মোবাইলে APK ইনস্টল করুন।
2. একটি ডিভাইসকে Host হিসেবে সেট করুন এবং ইউজার তৈরি করুন।
3. একই Wi-Fi-তে ক্লায়েন্ট ডিভাইসগুলো সংযুক্ত করে হোস্টের সঙ্গে পেয়ার করুন।
4. ইউজারের অনুমতি, মেনু, টেবিল, পেমেন্ট ও প্রিন্টার সেট করুন।
5. বাস্তবে ব্যবহারের আগে অর্ডার, KOT, পেমেন্ট, রিসিট ও ব্যাকআপ পরীক্ষা করুন।

## প্রধান ফিচার

| বিভাগ | সুবিধা |
|---|---|
| Dining | টেবিল, অ্যাক্টিভ অর্ডার ও কিচেন টিকিট |
| Pickup / Delivery | গ্রাহক অনুসন্ধান, চেকআউট ও রাইডার পরিচালনা |
| Menu | ক্যাটাগরি, সাইজ, পরিমাণ ও একসঙ্গে দাম পরিবর্তন |
| Billing | পেমেন্ট রেকর্ড, রিসিট, হিস্ট্রি, নিয়ন্ত্রিত বাতিল ও রিফান্ড |
| Rider | সেটেলমেন্ট ও হিসাব মিলানো |
| Displays | কিচেন, মেনু ও গ্রাহকের কিউ ডিসপ্লে |
| RAISA Connect | মেসেজ, ভয়েস নোট, WebRTC সিগন্যালিং, অনুমোদিত ইন্টারকম ও সম্মতিনির্ভর স্পিকার নিয়ন্ত্রণ |
| Admin | পৃথক অনুমতি, রিপোর্ট, ব্যাকআপ, রিস্টোর ও ডায়াগনস্টিক |
| Design | Emerald Gold, Light/Dark, বাংলা/ইংরেজি ও অ্যানিমেশন |

পেমেন্ট রেকর্ড করা মানেই পেমেন্ট গেটওয়ে দিয়ে টাকা স্থানান্তর নয়। এই সংস্করণে সক্রিয় ইনভেন্টরি, সুপারমার্কেট বা বারকোড মডিউল নেই।

## সম্পূর্ণ ফিচার নির্দেশিকা

### ১. রেস্টুরেন্ট ও অর্ডার
- Minimal Dining টেবিল গ্রিড, Active Orders, বিল রিকোয়েস্ট, টেবিলের দ্রুত অ্যাকশন এবং সার্ভিসের নাম/নেভিগেশন নিয়ন্ত্রণ।
- Dining, Pickup, Delivery; ছয় দিকের সার্ভিস ট্রান্সফার, অর্ডার সম্পাদনা, ইতিহাস এবং অনুমতিনির্ভর বাতিল। Quarter/Half/Full-এর মতো সাইজ, পুরো সাইজ কার্ডের quantity editor ও কিবোর্ড দিয়ে সংখ্যা ইনপুট। সক্রিয় ইনভেন্টরি নেই।
- পৃথক Smart Service Workflow: kitchen readiness bypass, হস্তান্তরে automatic ready, পূর্ণ পেমেন্টের শর্ত, completion visibility/confirmation, rider requirement এবং direct drop-off। যোগ্য অর্ডারের bulk handover।

### ২. গ্রাহক ও ডেলিভারি
- ফোনভিত্তিক Customer Book, একাধিক সংরক্ষিত ঠিকানা, গ্রাহক ব্যবস্থাপনা ও merge import/export। Delivery-তে আগে মেনু, পরে checkout; ফোন বাধ্যতামূলক, ঠিকানা ঐচ্ছিক। তিন ডিজিট থেকে অনুসন্ধান এবং সর্বোচ্চ তিনটি পৃথক সাজেশন।
- বাংলা সংখ্যা normalization, ফোনের দৈর্ঘ্য সেটিং, basket-এ delivery fee। Pickup-এর নিজস্ব checkout নিয়ম।
- Rider assignment, heartbeat/presence, capacity, automatic assignment, pickup/on the way/drop-off, ঠিকানা/বাতিল অনুরোধ, কম পেমেন্ট পর্যালোচনা ও rider cash custody। এটি লাইভ GPS tracking নয়।
- Bulk settlement, তারিখ/রাইডার/মুদ্রা ফিল্টার, ডিজিটাল সেটেলমেন্ট, reference, ST সংক্ষিপ্ত ইতিহাস ও টাকা গ্রহণকারীর নাম।

### ৩. বিল ও হিসাব
- Cash/bKash/Card এবং Nagad/Rocket/Bank Transfer-এর মতো কাস্টম পেমেন্ট পদ্ধতি; নাম, সক্রিয়/আর্কাইভ, ক্রম, সার্ভিসভিত্তিক অনুমতি ও reference সেটিং।
- Partial/full payment, split payment, VAT, discount, change, outstanding balance, নিয়ন্ত্রিত refund/cancel, sales ও product sales reports। কোনো স্বয়ংক্রিয় ব্যাংক বা মোবাইল টাকা স্থানান্তর নয়। ডেলিভারি সম্পন্ন হওয়া ও টাকা পরিশোধ আলাদা অবস্থা।

### ৪. কিচেন ও প্রিন্ট
- KOT, modified/cancelled/duplicate সতর্কতা, KOT search, ready-only Kitchen Monitor, K1/K3 layout, quantity/size/note; kitchen ticket-এ মূল্য থাকে না।
- পাঁচটি receipt design, 58/80 mm ও A4, live preview, thermal font/raster, PDF, সামঞ্জস্যপূর্ণ ESC/POS প্রিন্টিং, print history/retry/expiry ও অনুমতিনির্ভর bulk print cancellation।
- গ্রাহকের ফোন থাকলে WhatsApp receipt text; PDF share আলাদা। Request Bill, Bill, Save PDF, Share PDF ও Print পৃথক অ্যাকশন।

### ৫. মেনু, ডিজাইন ও ডিসপ্লে
- Category hierarchy, সাইজভিত্তিক মূল্য, নির্দিষ্ট টাকা/শতাংশে bulk price change, preview, সর্বশেষ পরিবর্তনের guarded undo, menu JSON import/export।
- দশটি থিম, Emerald Gold, বাংলা/English, সাতটি order list style, responsive toolbar, Classic/Smart header এবং gold touch animation (reduced motion সমর্থন)।
- Kitchen, External ও Menu-এর স্বাধীন Display Studio: থিম, কার্ড, কলাম, ফন্ট, রেডিয়াস, স্পেসিং, orientation, fullscreen, screen-awake ও অ্যানিমেশন। Menu Display read-only; External-এ শুধু queue/type/status, ব্যক্তিগত বা পেমেন্ট তথ্য নয়।

### ৬. Notification ও RAISA Connect
- Notification Studio, একবারের event alert, Bill/Rider shortcut, unread text/voice bell, Admin kitchen alert suppression ও offline indicator।
- স্টাফ text message, voice note record/stop/preview/pause/resume/discard/send এবং 1x/1.5x/2x playback। সর্বোচ্চ ৩০ সেকেন্ড, ১৯২ KiB raw/২৫৬ KiB encoded, মোট encoded audio quota ১২ MiB। Background বা live call recording নেই।
- Normal voice call signaling, ringtone/ringback, vibration, audio route, foreground opt-in PTT intercom, call history ও শেষ/পুরোনো কল স্বয়ংক্রিয়ভাবে বন্ধ। Remote speaker শুধু অনুমোদিত accepted call-এ গ্রাহক ডিভাইসের সম্মতিতে; remote microphone নেই। E2EE বা TURN relay নেই; বাস্তব দুই দিকের অডিও যাচাই বাকি।

#### নয়টি Communication Permission (v1.7.9)
| সেটিং | কাজ |
|---|---|
| Connect | প্রধান অনুমতি |
| Incoming voice calls | কল গ্রহণ |
| Outgoing voice calls | কল করা |
| Text send | মেসেজ পাঠানো |
| Voice note send | ভয়েস নোট; message permission-ও প্রয়োজন |
| PTT receive | Intercom গ্রহণ |
| PTT send | Admin/Manager/Cashier সীমা |
| Remote speaker | অনুমোদিত ভূমিকা ও অপর পক্ষের সম্মতি |
| Call history / older chat | পুরোনো কল/মেসেজ/অডিও |

Global settings, role ceiling ও individual grants একসঙ্গে প্রযোজ্য। এই editor দিয়ে Admin account সীমিত করা যায় না। অফলাইন ডিভাইসে অনুমতি প্রত্যাহার তাৎক্ষণিক নয়।

### ৭. অ্যাডমিন, নেটওয়ার্ক ও ডেটা সুরক্ষা
- একটি authoritative Android host, user management, role/individual permissions, session revoke, pairing/discovery, offline pending queue, replay protection, reports ও diagnostics।
- Host-only Backup & Restore Center: full/settings snapshot, passphrase-encrypted portable export, restore pre-check, history, off/6h/daily/weekly automatic backup। Local private snapshot portable encrypted export নয়।
- Appearance/settings/business data/factory database reset; password, safety snapshot, transactional guard; restore/reset-এ session revoke। আগে offline queue নিষ্পত্তি করতে হবে।
- Optional TLS-pinned remote access ডিফল্টে বন্ধ; private VPN উত্তম। Cloud multi-master বা বর্তমান Linux client compatibility নিশ্চিত নয়।

## সংস্করণ অনুযায়ী উল্লেখযোগ্য আপডেট

| সংস্করণ | আপডেট |
|---|---|
| 1.5.7–1.6.1 | Digital Menu, Backup Center, Print Queue, Display Studio |
| 1.6.3–1.6.4 | Service workflow, rider dispatch, delivery checkout |
| 1.6.5–1.6.7 | Notification Studio, bulk settlement, dynamic payment |
| 1.6.8–1.7.2 | Notification routing, একবার alert, request shortcut, settlement history |
| 1.7.3–1.7.7 | Financial search, Connect, Intercom, ringtone |
| 1.7.8 | Voice Notes, unread bell, Gold animation |
| 1.7.9 | Advanced Communication Permissions, call cleanup |
| 1.8.0 | Smart Adaptive Header |

## সিস্টেম আর্কিটেকচার

```mermaid
flowchart TD
    A[অ্যাডমিন / প্রধান হোস্ট] --> H[সার্ভার ও অর্ডার ইঞ্জিন]
    W[ওয়েটার] --> N[স্থানীয় Wi-Fi]
    M[ম্যানেজার / ক্যাশিয়ার] --> N
    K[কিচেন / ডিসপ্লে] <--> N
    R[রাইডার] <--> N
    N <--> H
    H <--> DB[(SQLite ডেটাবেজ)]
    H --> P[রিসিট ও KOT]
    H --> B[রিপোর্ট ও ব্যাকআপ]
    H <--> C[RAISA Connect]
```

## অর্ডার ও পেমেন্ট ওয়ার্কফ্লো

```mermaid
flowchart TD
    A[লগইন] --> B{অনুমোদিত সার্ভিস}
    B --> D[ডাইনিং]
    B --> P[পিকআপ]
    B --> L[ডেলিভারি]
    D --> O[পণ্য ও পরিমাণ নির্বাচন]
    P --> O
    L --> O
    O --> H[হোস্টে অর্ডার]
    H --> K[কিচেন প্রস্তুতি]
    H --> F[অনুমোদিত বিল]
    K --> R[প্রস্তুত / পরিবেশন / ডেলিভারি]
    R --> F
    F --> Q{পেমেন্ট}
    Q -->|বাকি বা আংশিক| U[বাকি হিসাব]
    U --> F
    Q -->|পরিশোধিত| T[রিসিট ও হিস্ট্রি]
    T --> X[রিপোর্ট]
```

অনুমতি অনুযায়ী রান্না শেষ হওয়ার আগেও পেমেন্ট হতে পারে; এটি সাধারণ কার্যপ্রবাহের চিত্র।

## ডেলিভারি ও সেটেলমেন্ট

```mermaid
flowchart LR
    A[ডেলিভারি অর্ডার] --> B[রাইডার নির্ধারণ]
    B --> C[ডেলিভারি]
    C --> D[পেমেন্ট রেকর্ড]
    D --> E[অনুমোদিত সেটেলমেন্ট]
    E --> F[হিসাব ও রিপোর্ট]
```

## v1.8.0 নতুন আপডেট

Smart Adaptive Header অনুমোদিত বাটনের সংখ্যার ভিত্তিতে নিজে সাজবে। ১, ২, ৩, ২+২, ৩+২, ৩+৩ বিন্যাস সমর্থিত। কোনো বাটন না থাকলে হেডার লুকানো থাকবে। ওয়েটারের শুধু Dining ও Active Orders অনুমোদিত থাকলে পাশাপাশি দুটি বাটন দেখাবে। Classic Header অপরিবর্তিত। Automatic, Manual ও Semi collapse মোড বজায় আছে।

## প্রযুক্তিগত তথ্য

| বিষয় | বিবরণ |
|---|---|
| প্যাকেজ | `com.raisakitchen.management` |
| ভার্সন / বিল্ড | `1.8.0-pro` / 94 |
| Android | min SDK 26, target/compile 35 |
| বিল্ড | JDK 17, Gradle 8.9, AGP 8.7.3 |
| ডেটাবেজ / প্রোটোকল | SQLite schema 6 / protocol 35 |
| নেটওয়ার্ক | TCP 8765, UDP 8766 discovery |
| ঐচ্ছিক রিমোট পোর্ট | TCP 18765, ডিফল্ট বন্ধ |

## Linux Mint / Android Studio দিয়ে বিল্ড

সোর্স ZIP Extract করে প্রজেক্টের মূল ফোল্ডারে যান। JDK 17, Android SDK Platform 35 ও প্রয়োজনীয় Build Tools ইনস্টল করে চালান:

```bash
export ANDROID_HOME="$HOME/Android/Sdk"
bash scripts/verify-source.sh
bash build-apk.sh
```

Debug APK: `app/build/outputs/apk/debug/app-debug.apk`। Termux-এ ARM-compatible SDK/toolchain ব্যবহার করুন।

## GitHub Actions

ZIP-এর পাশাপাশি Extract করা সোর্স ফাইল ও `.github/` ফোল্ডার আপলোড করুন। Android CI workflow থাকলে **Actions → Android CI → Run workflow** থেকে বিল্ড করুন। সফল হলে Artifacts ডাউনলোড করুন। Debug APK বা unsigned AAB সরাসরি production-signed আপডেট নয়।

```mermaid
flowchart LR
    A[সোর্স কোড] --> B[GitHub]
    B --> C[CI পরীক্ষা]
    C --> D[APK / AAB বিল্ড]
    D --> E[Artifacts]
    E --> F[ডিভাইস পরীক্ষা ও রিলিজ সাইনিং]
```

## পরীক্ষা ও নিরাপত্তা

পূর্ববর্তী রিপোর্ট অনুযায়ী ১২০টি adaptive-header, ৬৪টি visibility subset ও ৫৪টি role/mode/fold পরীক্ষা সফল হয়েছে। এগুলো সোর্স ও mock/browser পরীক্ষা; আপলোড করা APK-এর বাস্তব ডিভাইস পরীক্ষা এই README তৈরির সময় স্বাধীনভাবে করা হয়নি। প্রিন্টার, যোগাযোগ, সিঙ্ক, পেমেন্ট ও রিস্টোর পরীক্ষা বাকি।

আপডেটের আগে ব্যাকআপ নিন, pending sync শেষ করুন এবং আগের signing key ব্যবহার করুন। হোস্ট ও ক্লায়েন্ট একসঙ্গে আপডেট করুন। পুরনো অ্যাপ আনইনস্টল বা ডেটা ক্লিয়ার করবেন না। GitHub-এ signing key, পাসওয়ার্ড, গ্রাহকের তথ্য বা ব্যাকআপ আপলোড করবেন না। রিমোট ব্যবহারে private VPN উত্তম। কোনো ওপেন সোর্স লাইসেন্স ধরে নেওয়া হয়নি; প্রথমে Private repository রাখুন।


## মূল সোর্স পুনরায় যাচাই — ১৪ ডিসেম্বর ২০২৬

মূল `RAISA_Android_1.8.0_Adaptive_Header_RC.zip` ফাইল Extract করে ZIP integrity, `bash scripts/verify-source.sh` এবং `python3 tests/ui_v180_adaptive_header.py` চালানো হয়েছে। সবগুলো সফল। ৮৭টি Java ফাইলের syntax, JavaScript syntax, SQLite migration, payment, receipt ও permission regression পরীক্ষা সফল। Adaptive Header-এর ১২০টি layout, ৬৪টি visibility subset এবং ৫৪টি role/mode/fold পরীক্ষা সফল।

পুরোনো README-এর টেবিলে 1.7.4 / 88 ছিল; `app/build.gradle` অনুযায়ী সঠিক মান 1.8.0-pro / 94। GitHub Actions-এর artifact নামেও পুরোনো `RAISA-1.6.2-*` রয়েছে। শুধু README সংশোধন করা হয়েছে, কোড বা CI নয়।

Android SDK Platform 35 অনুপস্থিত থাকায় native APK build সম্পন্ন হয়নি। APK signature, বাস্তব ডিভাইস, প্রিন্টার ও অডিও পরীক্ষা করা হয়নি। Mock ও source পরীক্ষা সব কোডপথের পূর্ণ নিশ্চয়তা নয়।

সোর্স SHA-256: `3779888c152deb1029add44090f36de53907cc328d303779e0ed1b02c5b23d16`।

> Documentation revision: expanded from the exact v1.8.0 source archive, its bundled release history and previous project discussions. ZIP integrity and version metadata rechecked; previous test results are retained as historical evidence, not a fresh full regression run.
