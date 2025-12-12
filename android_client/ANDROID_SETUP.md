# Android Studio Setup - Step by Step

## ✅ Files are Ready!

Project structure created:
```
android_client/
├── app/
│   ├── src/main/
│   │   ├── java/com/federated/traffic/
│   │   │   └── MainActivity.java
│   │   ├── res/
│   │   │   ├── layout/
│   │   │   │   └── activity_main.xml
│   │   │   └── values/
│   │   │       ├── strings.xml
│   │   │       └── colors.xml
│   │   └── AndroidManifest.xml
│   └── build.gradle
├── build.gradle
├── settings.gradle
└── gradle.properties
```

## 🚀 Build APK in Android Studio

### Step 1: Open Project
```
1. Open Android Studio
2. File → Open
3. Select: c:\Users\maxch\MaxProjects\NLP\federated_learning\android_client
4. Click OK
5. Wait for Gradle sync (2-5 minutes)
```

### Step 2: Update Server IP
Edit `app/src/main/java/com/federated/traffic/MainActivity.java` line 18:
```java
private static final String SERVER_URL = "http://YOUR_PC_IP:8080";
```

Get your IP:
```bash
ipconfig
# Look for IPv4 Address (e.g., 192.168.1.100)
```

### Step 3: Build APK
```
1. Build → Build Bundle(s) / APK(s) → Build APK(s)
2. Wait for build (1-2 minutes)
3. Click "locate" in notification
4. APK location: app\build\outputs\apk\debug\app-debug.apk
```

### Step 4: Install on Phone
```
Option A: USB
1. Enable USB debugging on phone
2. Connect phone via USB
3. Run → Run 'app'

Option B: Manual
1. Copy app-debug.apk to phone
2. Open file on phone
3. Allow "Install from unknown sources"
4. Install
```

## 📱 Test the App

### 1. Start FL Server
```bash
cd c:\Users\maxch\MaxProjects\NLP\federated_learning
python server/fl_server.py
```

### 2. Open App on Phone
- Should show "Status: Loading..."
- After 2-3 seconds: Shows traffic data
- Notification appears if heavy traffic

### 3. Expected Display
```
Status: Moderate
Speed: 48.5 km/h
Vehicles: 32

AI Prediction
Prediction: Traffic flowing smoothly
```

## 🔧 Troubleshooting

### Gradle Sync Failed
```
File → Invalidate Caches → Invalidate and Restart
```

### Build Error
```
Build → Clean Project
Build → Rebuild Project
```

### Can't Connect to Server
- Check phone on same WiFi as PC
- Verify SERVER_URL has correct IP
- Test in browser: http://YOUR_IP:8080/traffic/status

### App Crashes
- Check Logcat in Android Studio
- Verify all permissions granted
- Ensure Android API 26+ (Android 8.0+)

## 📸 For Demo/Report

**Screenshots to capture:**
1. Android Studio with project open
2. Build successful notification
3. App running on phone
4. Traffic notification
5. Server logs showing app connection

## 🎯 Alternative: Use Emulator

If no physical phone:
```
1. Tools → Device Manager
2. Create Virtual Device
3. Select Pixel 4 (or any)
4. Download system image (API 34)
5. Run → Run 'app'
6. App opens in emulator
```

**Note:** Emulator uses `10.0.2.2` to access host PC:
```java
private static final String SERVER_URL = "http://10.0.2.2:8080";
```

## ✅ Success Criteria

- [ ] Project opens in Android Studio
- [ ] Gradle sync completes
- [ ] APK builds successfully
- [ ] App installs on phone/emulator
- [ ] App shows traffic data
- [ ] Notifications work

Done! 🎉
