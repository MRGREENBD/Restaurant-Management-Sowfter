# Security policy

This repository is a source release candidate, not a security-certified production release. Prefer private repositories and private VPN connections. Remote access is off by default. The remote provisioning key is shared among clients; disabling/re-enabling remote access rotates it. See `docs/V143_RELEASE.md` for limitations, including existing session behavior and untested Android TLS/WAN operation.

Report a suspected vulnerability privately to the repository owner (or use GitHub private vulnerability reporting if enabled). Do not post customer records, IP addresses, secrets, account credentials, backup files, or exploit details in public issues. Include affected version, redacted steps, impact and expected behavior. Do not test against a live restaurant without authorization.

Before deployment: verify TLS identity, device authorization, key revocation, offline replay, restore, payments, printing and long-running stability. Use strong unique passwords. Keep signing material outside the repository. If a secret is committed, revoke/rotate it immediately; deleting the file alone does not remove it from history.
