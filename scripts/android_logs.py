import subprocess
import time
from datetime import datetime, timedelta
import os

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

def get_logcat():
    """
    Extract Android logcat logs using auto-detected buffer duration.
    Detects the oldest available log and extracts all available logs.
    Falls back to 7 days if detection fails.
    """
    from scripts.detect_log_buffer import detect_buffer
    
    # Try to detect the actual buffer duration
    buffer_info = detect_buffer()
    
    if buffer_info['success'] and buffer_info['oldest_timestamp']:
        # Use the detected oldest timestamp
        since = buffer_info['oldest_timestamp'].strftime("%m-%d %H:%M:%S.000")
        print(f"📊 Detected log buffer: {buffer_info['duration_hours']:.2f} hours ({buffer_info['duration_days']:.2f} days)")
        print(f"   Oldest log: {buffer_info['oldest_timestamp']}")
    else:
        # Fallback to 7 days if detection fails
        since = (datetime.now() - timedelta(days=7)).strftime("%m-%d %H:%M:%S.000")
        print(f"⚠️ Could not detect buffer duration: {buffer_info.get('error', 'Unknown error')}")
        print(f"   Using fallback: 7 days")
    
    with open("logs/android_logcat.txt", "w", encoding="utf-8") as f:
        subprocess.run(["adb", "logcat", "-d", "-v", "time", "-T", since],
                       stdout=f, check=True)
    
    return buffer_info  # Return info for GUI display

def get_call_logs():
    """
    Extract Android call logs using the adb content query command.
    """
    try:
        result = subprocess.run(
            ["adb", "shell", "content", "query", "--uri", "content://call_log/calls"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True
        )
        output = result.stdout if result.stdout else "⚠️ No call logs found."
    except Exception as e:
        output = f"⚠️ Failed to extract call logs: {str(e)}"
    with open("logs/call_logs.txt", "w", encoding="utf-8") as f:
        f.write(output)

def get_sms_logs():
    """
    Extract Android SMS logs using the adb content query command.
    """
    try:
        result = subprocess.run(
            ["adb", "shell", "content", "query", "--uri", "content://sms"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True
        )
        output = result.stdout if result.stdout else "⚠️ No SMS logs found."
    except Exception as e:
        output = f"⚠️ Failed to extract SMS logs: {str(e)}"
    print("🔍 STDOUT:\n", output)
    with open("logs/sms_logs.txt", "w", encoding="utf-8") as f:
        f.write(output)

def monitor_logs(callback):
    """
    Continuously monitor logs from 'adb logcat -v time'
    and call the provided callback for each line.
    Added error-handling to avoid crashes if the callback fails.
    """
    process = subprocess.Popen(
        ['adb', 'logcat', '-v', 'time'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )
    try:
        while True:
            line = process.stdout.readline()
            if not line:
                # Means process ended or no device output
                break
            try:
                callback(line.rstrip('\n'))
            except Exception as cb_e:
                print("Error in callback:", cb_e)
            # Sleep briefly to avoid CPU hogging
            time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print("Error in monitor_logs:", e)
    finally:
        try:
            process.terminate()
        except Exception as term_e:
            print("Error terminating process:", term_e)
