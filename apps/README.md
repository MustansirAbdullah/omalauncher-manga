# The two helper apps

Both are optional and tiny, have no screen of their own, and only send what they read to the launcher's Linux on `127.0.0.1`. There, `bin/steps-listen` waits for it. The pages start that by themselves.

- **here**: looks once an hour where the phone is and has the city drawn there.
- **steps**: reads the last 30 days every 15 minutes. The day's total is Samsung Health's, through Health Connect. When and how far you walked comes from the phone's own log of walks there. For another step counter change `SAMSUNG` in `Read.java`.

Both need Android 14 or newer. There are no ready made files, so build them with a JDK, Python and the Android SDK (platform 34 and its build-tools):

```sh
export ANDROID_HOME=~/Android/Sdk
bash build.sh here
bash build.sh steps
adb install here.apk
adb install steps.apk
```

Open each once to give it its permissions. For steps, turn on Samsung Health's sharing with Health Connect first.

`build.sh` is a simplified version of the script these were first built with, and has not been run end to end yet. Please open an issue if it fails.
