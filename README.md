
<div align="center">

# FORGE

### Strength & Progress

A premium, offline-first Android fitness tracker for strength training, hypertrophy and calisthenics.

Build your routine, log your sets, track your progress and achieve your fitness goals. No account, no internet, no subscriptions.

[![Download APK](https://img.shields.io/badge/Download-Android_APK-84CC16?style=for-the-badge&logo=android&logoColor=white)](https://github.com/Jeet10/forge-android/releases/latest/download/FORGE.apk)

[![Release](https://img.shields.io/github/v/release/Jeet10/forge-android?style=flat-square&label=Release&color=84CC16)](https://github.com/Jeet10/forge-android/releases/latest)
![Platform](https://img.shields.io/badge/Platform-Android-3DDC84?style=flat-square&logo=android)
![Storage](https://img.shields.io/badge/Storage-Offline-4285F4?style=flat-square)
![Privacy](https://img.shields.io/badge/Privacy-Local_First-8B5CF6?style=flat-square)

[All releases](https://github.com/Jeet10/forge-android/releases) · [Changelog](CHANGELOG.md) · [Build from source](#build-from-source)

</div>

---


## Install on Android

FORGE requires **Android 8.0 or later**.

1. Download `FORGE.apk` from the [latest release](https://github.com/Jeet10/forge-android/releases/latest). If the release has no APK, use the [build instructions](#build-from-source).
2. Open the APK from your Downloads folder. If Android prompts you, allow installation from the app you used to open the file. You can revoke that permission afterward.
3. Tap **Install**, then open **FORGE**.

**Updating an existing installation?** Export a [JSON backup](#backups-and-privacy) first. Android requires a matching signing key for an in-place update. Uninstalling FORGE erases its local data. Version 5.0 and earlier used temporary keys, so moving to 5.1 needs one last uninstall: export a backup, uninstall, install 5.1, then choose **Restore a backup**.

## Your first workout

On first launch, choose how you want to train.

| Option | What happens |
| --- | --- |
| **Full body**, **Push / Pull / Legs** or **Upper / Lower** | Start with a ready-made plan and go straight to Home. |
| **Build my own** | Open the plan editor and choose your own days and exercises. |
| **Restore a backup** | Select a FORGE JSON backup and confirm the restore to bring back your routine, settings, and history. |

Tap **Start workout** on Home. Enter the weight and reps or duration for each set, then tap **✓** to log it. A weight you enter carries to the remaining sets. Grey reps are from last time, and tapping **✓** without typing logs them again. Use **⋯** beside a set or exercise for set type, reps in reserve, rest time, supersets and notes. Tap **Finish** to save the session to your history. FORGE keeps unfinished workouts as drafts.

To change your schedule, open the **Plan** tab. For an explanation of the training options and records, open **More → Quick guide**.

## Training features

- **Workout planning** — Save and switch between plans, reorder exercises and days, and add rest days to a repeating plan of any length.
- **Exercise library** — Browse 52 built-in exercises with technique notes and muscle diagrams. Create custom exercises and choose their units, target muscles, and rest times.
- **Set logging** — Track warm-ups, working sets, failure sets, supersets, notes, and optional reps in reserve (RIR).
- **Progress tracking** — Review sessions on a calendar, compare training volume by muscle group, and track goals, body measurements, and progress photos.
- **Gym profiles** — Keep records separate when equipment or units differ between gyms.
- **Comebacks and lighter training** — Establish a new working baseline after a break while keeping past records, or pause progression suggestions during lighter training.

### How FORGE compares lifts

**Latest** uses the first completed working or failure set from your latest comparable session. **Best** uses the highest recorded non-warm-up load, including imported reference weights. An imported reference can count towards your best without creating a workout on the calendar.

### Rest timers

Open **More → Allow rest alerts** to enable notifications and, where available, exact alarms. Add the **FORGE Rest** widget to your Android home screen to see the countdown.

Try a short timer with your screen locked. Battery restrictions can delay alerts, and reminders may be lost after a reboot or force-stop.

## Backups and privacy

FORGE stores Android data locally in SQLite. The app requests no internet permission and provides no cloud sync. Keep a backup outside the app before changing devices, reinstalling, or clearing app data.

Under **More → Your backup**, choose the format that fits your task.

| Action | Use it to |
| --- | --- |
| **Save a backup** | Save a restorable copy of your data, including progress photos. Keep this file private. |
| **Restore a backup** | Load a saved backup into an existing installation. |
| **Export as spreadsheet (CSV)** | Review workout history in a spreadsheet. Use JSON for restores. |

**Restoring a backup replaces all local data.** Export your current data first if you want to keep it.

## Browser preview

Open [index.html](app/src/main/assets/index.html) locally in a desktop browser. If local files are restricted, run this command from the repository root and visit [localhost:8000](http://localhost:8000/).

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory app/src/main/assets
```

The preview uses browser local storage. Transfer data between the preview and Android with a JSON backup. Browser storage limits can affect large photo collections, and background timer alerts depend on the browser.

## Build from source

The Android app runs the bundled HTML, CSS, and JavaScript interface in a WebView. Java handles SQLite storage, file selection, alarms, notifications, and the home-screen widget.

### Local debug build

Install JDK 17, Gradle 8.9, Android SDK Platform 35, and Build Tools 35.0.0. The project uses Android Gradle Plugin 8.7.3. A Gradle wrapper is not bundled.

Open the repository root in Android Studio or run the following command from that directory with Gradle on your PATH.

```sh
gradle :app:assembleDebug
```

The debug APK is written to `app/build/outputs/apk/debug/app-debug.apk`.

### GitHub Actions

The [Build FORGE APK workflow](.github/workflows/build-apk.yml) runs on pushes to `main` and supports manual runs from **Actions → Build FORGE APK → Run workflow**.

Every build is signed with the project's release key and gets a higher `versionCode`, so it installs over the previous one and keeps your data. The workflow stops if the key is not set up. See [Signing](docs/SIGNING.md).

Download the **FORGE-APK** artifact from a successful run and extract `FORGE.apk`. Artifacts are retained for 30 days.

Keep the application ID `com.j33t.forge`. Local debug builds use a different key, so they cannot update an app installed from this workflow.

### Publish a release

1. Raise `versionName` in `app/build.gradle` and the version on the More page in `index.html`. Rename the top section of `CHANGELOG.md` to the new version, such as `## 5.2`.
2. Merge to `main` and wait for **Build FORGE APK** to finish. Test that APK on a phone.
3. Open **Actions → Publish release → Run workflow** and run it on `main`.

The [Publish release workflow](.github/workflows/publish-release.yml) publishes the APK from step 2 and uses the changelog section as the notes. It stops if the version is already published, the notes are missing or the signing key is wrong.

## Testing

The browser suites use Python, Playwright, and Chromium. They expect Chromium at `/usr/bin/chromium` and write screenshots to Linux paths including `/tmp` and `/mnt/data`. Adjust those paths for your environment.

```sh
python -m pip install playwright
python test_browser.py
python test_v2.py
python test_v3.py
python test_v4.py
python test_v5.py
python test_v6.py
python test_v7.py
python test_v8.py
```

The tests simulate browser storage and cover workout logging, migrations, onboarding, backup restoration, exercise editing, and calendar gestures. Verify SQLite persistence, file and photo pickers, lock-screen notifications, and the widget separately on Android.
