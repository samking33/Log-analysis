# iOS Forensic Support - Quick Start Guide

## Overview

The Android Forensic Tool now supports iOS devices! This extension provides:
- ✅ iOS device detection via libimobiledevice
- ✅ System log extraction
- ✅ Crash report extraction  
- ✅ Unified device abstraction (Android + iOS)
- ⚠️ Limited functionality on non-jailbroken devices

---

## Installation

### 1. Install libimobiledevice (Already Done!)

```bash
brew install libimobiledevice ideviceinstaller
```

**Verify installation:**
```bash
idevice_id -l  # Should list connected iOS devices
```

---

## Quick Test

### Connect iOS Device

1. Connect iPhone/iPad via USB
2. **Trust this computer** on iOS device when prompted
3. Run detection test:

```bash
cd /Users/fsociety/Downloads/android-forensic-tool-master
/usr/bin/python3 device_interface.py
```

**Expected output:**
```
✅ Found 1 device(s):

   Platform: IOS
   Model: iPhone 14 Pro
   OS Version: iOS 17.1
```

---

## Extract iOS Logs

### Option 1: Standalone iOS Tool

```bash
/usr/bin/python3 ios_device.py
```

This will:
- Detect connected iOS device
- Capture system logs for 30 seconds  
- Extract crash reports
- Save to `logs/ios_syslog.txt` and `logs/ios_crashes/`

### Option 2: Use Device Interface

```python
from ios_device import IOSDevice

device = IOSDevice()
if device.detect_device():
    info = device.get_device_info()
    print(f"Connected: {info['model']} - {info['os_version']}")
    
    # Extract logs (30 second capture)
    device.extract_system_logs("logs/ios_syslog.txt", duration_seconds=30)
    
    # Extract crash reports
    device.extract_crash_reports("logs/ios_crashes/")
```

---

## iOS Capabilities & Limitations

### ✅ Available (Non-Jailbroken)

| Feature | Description |
|---------|-------------|
| System Logs | Live capture via `idevicesyslog` (30s-5min recommended) |
| Crash Reports | All crash reports stored on device |
| Device Info | Model, iOS version, serial number, etc. |
| Basic Analysis | System-level activity and errors |

### ❌ Not Available (Non-Jailbroken)

| Feature | Reason |
|---------|--------|
| Historical Logs | iOS doesn't persist old syslogs |
| App Logs | Sandboxed - inaccessible without jailbreak |
| SMS/Call Logs | Requires backup extraction or jailbreak |
| File System Access | Protected by iOS security |
| Network Capture | Requires developer tools or jailbreak |

### ✅ Additional (Jailbroken Only)

- Full file system access
- App-specific logs
- SMS/Call logs direct access
- Persistent system logs
- Network traffic monitoring

---

## File Structure

**New Files:**
```
android-forensic-tool-master/
├── device_interface.py      # Abstract device interface
├── android_device.py         # Android implementation
├── ios_device.py             # iOS implementation
├── logs/
│   ├── ios_syslog.txt       # iOS system logs
│   └── ios_crashes/         # Crash reports directory
└── IOS_FORENSIC_README.md   # This file
```

---

## Usage Examples

### 1. Auto-Detect Device Type

```python
from device_interface import get_primary_device

device = get_primary_device()  # Auto-detects Android or iOS

if device:
    print(f"Platform: {device.get_platform()}")
    info = device.get_device_info()
    print(f"Device: {info['model']}")
    
    # Extract logs (works for both platforms!)
    device.extract_system_logs("logs/device_logs.txt")
```

### 2. iOS-Specific Extraction

```python
from ios_device import IOSDevice

ios = IOSDevice()
if ios.detect_device():
    # Capture logs for 60 seconds
    ios.extract_system_logs("logs/ios_syslog.txt", duration_seconds=60)
    
    # Get crash reports
    ios.extract_crash_reports("logs/ios_crashes/")
```

### 3. Dual Device Support

```python
from device_interface import detect_connected_devices

devices = detect_connected_devices()

for device in devices:
    platform = device.get_platform()
    info = device.get_device_info()
    
    print(f"{platform.upper()}: {info['model']}")
    
    # Extract from all connected devices
    device.extract_system_logs(f"logs/{platform}_logs.txt")
```

---

## iOS Log Format

**Example iOS System Log:**
```
Nov 25 15:05:42 iPhone SpringBoard[123]: <Notice>: App launched: com.apple.camera
Nov 25 15:05:43 iPhone kernel[0]: <Notice>: Memory pressure: normal
Nov 25 15:05:44 iPhone CommCenter[456]: <Warning>: Network state changed
```

**Log Components:**
- **Timestamp**: `Nov 25 15:05:42`
- **Device**: `iPhone`
- **Process**: `SpringBoard[PID]`
- **Level**: `<Notice>`, `<Warning>`, `<Error>`
- **Message**: Log content

---

## Integration with Main Tool (Future)

To integrate with the main GUI tool, we would:

1. **Modify `main.py`:**
   - Replace direct `get_logcat()` calls with device abstraction
   - Auto-detect device type on connection
   - Show platform-specific tabs

2. **Update GUI:**
   - Add device selector dropdown
   - Show "Android Logs" OR "iOS Logs" tabs based on device
   - Unified threat detection for both platforms

3. **Extend Threat Detection:**
   - Add iOS-specific signatures
   - Jailbreak detection
   - MDM profile abuse detection

**This foundation is now in place - full integration is ~4-6 hours of work.**

---

## Troubleshooting

### "No iOS device detected"

**Check:**
1. Device is connected via USB (not just Wi-Fi)
2. You've tapped "Trust" on the iOS device
3. libimobiledevice is installed: `brew list libimobiledevice`
4. Device shows up: `idevice_id -l`

### "Permission denied" or pairing errors

**Fix:**
1. Unlock iOS device
2. Delete pairing: `idevicepair unpair`
3. Re-pair: `idevicepair pair`
4. Trust this computer again on iOS

### "No logs captured"

**iOS logs are live-only on non-jailbroken devices:**
- Increase capture duration: `duration_seconds=120` (2 minutes)
- Trigger activity on device while capturing
- Check `logs/ios_syslog.txt` - may be small if device is idle

---

## Next Steps

1. **Test with your iOS device:**
   ```bash
   /usr/bin/python3 ios_device.py
   ```

2. **Review captured logs:**
   ```bash
   cat logs/ios_syslog.txt
   ls logs/ios_crashes/
   ```

3. **Analyze with threat scanner:**
   ```bash
   /usr/bin/python3 threat_scanner.py
   # Add iOS log path support
   ```

4. **(Optional) Full GUI integration:**
   - Modify main.py to use device abstraction
   - Add device type selector
   - Platform-specific log viewers

---

## Summary

✅ **What's Working:**
- iOS device detection
- System log extraction (live capture)
- Crash report extraction
- Unified device interface
- Works alongside existing Android support

⚠️ **Limitations:**
- Non-jailbroken devices have limited log access
- Live capture only (no historical logs)
- SMS/Call logs require backup analysis

🚀 **Ready to Use:**
Run `/usr/bin/python3 ios_device.py` with an iOS device connected!
