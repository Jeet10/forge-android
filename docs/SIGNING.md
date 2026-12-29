# Signing FORGE

Android installs an update only if it is signed with the same key as the installed app. The GitHub workflow signs every APK with one permanent key, which you create once and store as a GitHub secret.

**Never commit the key or share its password. If you lose either one, you can no longer update the installed app.**

## 1. Create the key

You need `keytool`, which comes with Java and Android Studio.

**Windows (PowerShell)**

```powershell
cd $HOME
keytool -genkeypair -v -storetype PKCS12 -keystore forge-release.p12 -alias forge -keyalg RSA -keysize 4096 -validity 10000
```

If `keytool` is not found and Android Studio is installed, run this first, then try again:

```powershell
$env:Path += ";$env:ProgramFiles\Android\Android Studio\jbr\bin"
```

**macOS or Linux**

```sh
cd ~
keytool -genkeypair -v -storetype PKCS12 -keystore forge-release.p12 -alias forge -keyalg RSA -keysize 4096 -validity 10000
```

Choose a strong password when asked. It stays hidden as you type. The name and organization questions are optional, but your answers are visible to anyone who has the APK. Type `yes` to confirm. Keep the alias `forge`, because the build expects it.

## 2. Copy the key as text

This puts the key on your clipboard.

| System | Command |
| --- | --- |
| Windows (PowerShell) | `[Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\forge-release.p12")) \| Set-Clipboard` |
| macOS | `base64 -i ~/forge-release.p12 \| pbcopy` |
| Linux | `base64 -w0 ~/forge-release.p12`, then copy the output |

## 3. Add two GitHub secrets

In the repository, open **Settings → Secrets and variables → Actions → New repository secret** and add:

| Name | Value |
| --- | --- |
| `FORGE_KEYSTORE_BASE64` | The text from step 2 |
| `FORGE_KEYSTORE_PASSWORD` | The password from step 1 |

GitHub never shows a secret again after you save it.

## 4. Back up the key

Save `forge-release.p12` and its password somewhere safe outside this repository, such as a password manager. Then copy something else to clear your clipboard.

## 5. Build

Open **Actions → Build FORGE APK → Run workflow**. When it finishes, download **FORGE-APK**. The **Check signature** step prints the certificate's SHA-256 digest, which should be the same for every build.
