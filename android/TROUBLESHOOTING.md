# Troubleshooting Speech Recognition

## Common Issues with Microphone Access

### 1. **Android Emulator Issues** ⚠️

**Problem**: Android emulators often have problems with microphone access, even if configured.

**Solutions**:
- **Best solution**: Test on a **physical Android device** instead of an emulator
- If you must use an emulator:
  1. In Android Studio, go to **Tools → Device Manager**
  2. Click the **pencil icon** (Edit) next to your emulator
  3. Click **Show Advanced Settings**
  4. Under **Audio**, make sure:
     - **Microphone** is set to your system's microphone
     - **Host Audio Backend** is set to **Automatic** or **Windows Audio**
  5. Click **Finish** and restart the emulator

### 2. **Microphone Permission Not Granted**

**Check**:
- When you first run the app, it should ask for microphone permission
- If you denied it, go to **Settings → Apps → Robot Chat → Permissions → Microphone** and enable it

**In the app**:
- Look for toast messages indicating permission status
- Check Logcat for "Permission" tags to see permission status

### 3. **No Microphone Detected**

**Symptoms**:
- App shows "No microphone detected" message
- Speech recognition never starts

**Solutions**:
- Verify your device/emulator has a microphone
- For emulators: Configure microphone in emulator settings (see #1)
- For physical devices: Check if microphone works in other apps (like voice recorder)

### 4. **Speech Recognition Not Available**

**Symptoms**:
- App shows "Speech recognition is not available" message
- SpeechRecognizer.isRecognitionAvailable() returns false

**Solutions**:
- **Install Google App**: Speech recognition requires Google services
- On emulator: Make sure you're using an emulator with Google Play Services
- On physical device: Ensure Google app is installed and updated

### 5. **Testing Microphone Access**

**Quick Test**:
1. Open the app
2. Check Logcat (Android Studio → Logcat tab)
3. Look for messages with tags:
   - `DeviceInfo` - Shows if microphone is detected and if running on emulator
   - `Permission` - Shows permission status
   - `SpeechRecognition` - Shows speech recognition events

**What to look for**:
```
DeviceInfo: Has microphone: true/false
DeviceInfo: Is emulator: true/false
Permission: RECORD_AUDIO permission status: 0 (0 = granted, -1 = denied)
SpeechRecognition: Ready for speech - microphone should be active now
SpeechRecognition: Beginning of speech - audio detected!
```

### 6. **Windows-Specific Issues**

If you're on Windows and using an emulator:

1. **Check Windows Microphone Privacy Settings**:
   - Go to **Settings → Privacy → Microphone**
   - Make sure "Allow apps to access your microphone" is ON
   - Make sure "Allow desktop apps to access your microphone" is ON

2. **Check Android Studio Permissions**:
   - Android Studio might need microphone permission
   - Check Windows privacy settings for Android Studio

3. **Test Microphone in Windows**:
   - Open **Settings → System → Sound → Test your microphone**
   - Make sure Windows can hear you before testing in the app

### 7. **Physical Device Testing** (Recommended)

**Why physical devices are better**:
- Real microphone hardware
- No emulator configuration issues
- Better performance
- More accurate testing

**Steps**:
1. Enable **USB Debugging** on your Android device
2. Connect device via USB
3. In Android Studio, select your physical device instead of emulator
4. Run the app

### 8. **Debugging Steps**

1. **Check Logcat** when you tap "Start Recording":
   ```
   Look for:
   - Permission: RECORD_AUDIO permission status
   - SpeechRecognition: Ready for speech
   - SpeechRecognition: Beginning of speech (when you speak)
   - SpeechRecognition: Results: [your text]
   ```

2. **Check for Errors**:
   - Look for red error messages in Logcat
   - Check toast messages in the app
   - Common errors:
     - `ERROR_INSUFFICIENT_PERMISSIONS` - Permission not granted
     - `ERROR_AUDIO` - Microphone/audio issue
     - `ERROR_NO_MATCH` - Speech not recognized (try speaking more clearly)

3. **Test Microphone Separately**:
   - Use Android's built-in Voice Recorder app
   - If that doesn't work, the issue is with the device/emulator, not your app

### 9. **Alternative: Use Intent-Based Recognition (Fallback)**

If `SpeechRecognizer` doesn't work, the app can fall back to Intent-based recognition (shows Google's speech dialog). This is already implemented as a backup.

## Quick Checklist

- [ ] Testing on physical device (not emulator)
- [ ] Microphone permission granted
- [ ] Google app/services installed
- [ ] Windows microphone privacy settings enabled
- [ ] Microphone works in other apps
- [ ] Checked Logcat for error messages
- [ ] Device has microphone hardware

## Still Not Working?

1. **Share Logcat output** - Copy the relevant log messages
2. **Device information** - What device/emulator are you using?
3. **Android version** - What Android version?
4. **Error messages** - Any specific error messages?

