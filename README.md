# STIVIN

A small Kivy Android app for basic internet connectivity diagnostics and local history.

## Included
- Pastel Kawaii-inspired interface
- One-tap internet reachability check
- Local SQLite history stored on the device
- GitHub Actions workflow to build a debug APK

## Safety scope
This starter app performs connectivity diagnostics only. It does not guess, generate,
or automatically test passwords, vouchers, or credentials, and it does not bypass
portal authentication.

## Build
Push these files to the `main` branch. GitHub Actions will build a debug APK.
Open the repository's **Actions** tab, select **Build STIVIN APK**, then download
the `STIVIN-debug-APK` artifact after the workflow succeeds.
