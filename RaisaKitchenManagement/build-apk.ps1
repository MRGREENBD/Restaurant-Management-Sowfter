$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!$env:ANDROID_HOME) { if ($env:ANDROID_SDK_ROOT) { $env:ANDROID_HOME=$env:ANDROID_SDK_ROOT } else { $env:ANDROID_HOME="$env:LOCALAPPDATA\Android\Sdk" } }
if (!(Test-Path "$env:ANDROID_HOME\platforms\android-35\android.jar")) { throw 'Install Android SDK Platform 35 and set ANDROID_HOME.' }
$dir=Join-Path $env:USERPROFILE '.gradle\raisa-bootstrap'
New-Item -ItemType Directory -Force $dir | Out-Null
$zip=Join-Path $dir 'gradle-8.9-bin.zip'
$gradle=Join-Path $dir 'gradle-8.9\bin\gradle.bat'
if (!(Test-Path $gradle)) {
 Invoke-WebRequest 'https://services.gradle.org/distributions/gradle-8.9-bin.zip' -OutFile $zip
 if ((Get-FileHash $zip -Algorithm SHA256).Hash.ToLower() -ne 'd725d707bfabd4dfdc958c624003b3c80accc03f7037b5122c4b1d0ef15cecab') { throw 'Gradle checksum mismatch' }
 Expand-Archive $zip $dir -Force
}
& $gradle --no-daemon assembleDebug
if ($LASTEXITCODE -ne 0) { throw 'Gradle build failed' }
Get-FileHash 'app\build\outputs\apk\debug\app-debug.apk' -Algorithm SHA256
