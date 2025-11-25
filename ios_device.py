"""
ios_device.py

iOS device implementation using libimobiledevice.
Supports both jailbroken and non-jailbroken devices with appropriate limitations.
"""

import subprocess
import os
import shutil
from datetime import datetime
from device_interface import DeviceInterface


class IOSDevice(DeviceInterface):
    """iOS device implementation."""
    
    def __init__(self):
        super().__init__()
        self.platform = "ios"
        self.is_jailbroken = False
        self._check_tools_available()
    
    def _check_tools_available(self) -> bool:
        """Check if libimobiledevice tools are installed."""
        required_tools = ['idevice_id', 'ideviceinfo', 'idevicesyslog', 'idevicecrashreport']
        
        for tool in required_tools:
            if not shutil.which(tool):
                print(f"⚠️  Warning: {tool} not found. Install libimobiledevice:")
                print(f"   brew install libimobiledevice")
                return False
        return True
    
    def detect_device(self) -> bool:
        """Check if iOS device is connected."""
        try:
            result = subprocess.run(
                ['idevice_id', '-l'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Parse output - each line is a device UDID
            devices = [line.strip() for line in result.stdout.strip().split('\n') if line.strip()]
            
            self.is_connected = len(devices) > 0
            
            if self.is_connected and devices:
                self.device_id = devices[0]  # Use first device
                
                # Check jailbreak status
                self._detect_jailbreak()
            
            return self.is_connected
            
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.is_connected = False
            return False
    
    def _detect_jailbreak(self) -> bool:
        """
        Detect if device is jailbroken.
        
        Checks for:
        - Cydia app
        - SSH service
        - Common jailbreak files
        """
        # TODO: Implement jailbreak detection
        # For now, assume non-jailbroken
        self.is_jailbroken = False
        return self.is_jailbroken
    
    def get_device_info(self) -> dict:
        """Get iOS device information."""
        if not self.is_connected:
            return {'error': 'Device not connected'}
        
        try:
            result = subprocess.run(
                ['ideviceinfo', '-u', self.device_id],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # Parse key-value pairs from ideviceinfo
            info_dict = {}
            for line in result.stdout.split('\n'):
                if ': ' in line:
                    key, value = line.split(': ', 1)
                    info_dict[key.strip()] = value.strip()
            
            self.device_model = info_dict.get('DeviceName', info_dict.get('ProductType', 'Unknown'))
            self.os_version = f"iOS {info_dict.get('ProductVersion', 'Unknown')}"
            
            return {
                'platform': 'iOS',
                'model': self.device_model,
                'os_version': self.os_version,
                'device_id': self.device_id,
                'device_name': info_dict.get('DeviceName', 'Unknown'),
                'serial_number': info_dict.get('SerialNumber', 'Unknown'),
                'jailbroken': self.is_jailbroken
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def extract_system_logs(self, output_path: str, duration_seconds: int = 30) -> bool:
        """
        Extract iOS system logs using idevicesyslog.
        
        Args:
            output_path: Path to save logs
            duration_seconds: How long to capture logs (default: 30s)
        
        Returns:
            bool: True if successful
        """
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            print(f"📱 Capturing iOS system logs for {duration_seconds} seconds...")
            print(f"   (This captures live logs - older logs may not be available on non-jailbroken devices)")
            
            with open(output_path, 'w', encoding='utf-8', errors='replace') as f:
                # Write header
                f.write(f"iOS System Logs - Captured at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Device: {self.device_model} ({self.os_version})\n")
                f.write("=" * 80 + "\n\n")
                
                # Capture logs for specified duration
                process = subprocess.Popen(
                    ['idevicesyslog', '-u', self.device_id],
                    stdout=f,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                
                try:
                    # Wait for specified duration
                    process.wait(timeout=duration_seconds)
                except subprocess.TimeoutExpired:
                    # Kill after timeout (expected behavior)
                    process.terminate()
                    process.wait()
            
            print(f"✅ iOS logs saved to {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error extracting iOS logs: {e}")
            return False
    
    def extract_crash_reports(self, output_dir: str) -> bool:
        """
        Extract crash reports from iOS device.
        
        Args:
            output_dir: Directory to save crash reports
        
        Returns:
            bool: True if successful
        """
        try:
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            print(f"📱 Extracting iOS crash reports...")
            
            # Use idevicecrashreport to extract crash reports
            result = subprocess.run(
                ['idevicecrashreport', '-u', self.device_id, '-e', output_dir],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                # Count extracted reports
                crash_files = [f for f in os.listdir(output_dir) if f.endswith('.crash') or f.endswith('.ips')]
                print(f"✅ Extracted {len(crash_files)} crash report(s)")
                return True
            else:
                print(f"⚠️  No crash reports found or extraction failed")
                return False
                
        except Exception as e:
            print(f"❌ Error extracting crash reports: {e}")
            return False
    
    def extract_app_logs(self, output_dir: str) -> bool:
        """
        Extract app-specific logs (requires jailbreak).
        
        Args:
            output_dir: Directory to save app logs
        
        Returns:
            bool: True if successful
        """
        if not self.is_jailbroken:
            print("⚠️  App log extraction requires a jailbroken device")
            return False
        
        # TODO: Implement for jailbroken devices
        print("⚠️  App log extraction for jailbroken devices not yet implemented")
        return False


if __name__ == '__main__':
    print("iOS Device Module Test\n")
    
    device = IOSDevice()
    
    if device.detect_device():
        print("✅ iOS device detected!")
        info = device.get_device_info()
        print(f"   Model: {info.get('model')}")
        print(f"   OS: {info.get('os_version')}")
        print(f"   Device Name: {info.get('device_name')}")
        print(f"   Jailbroken: {'Yes' if info.get('jailbroken') else 'No'}")
        
        print("\nExtracting logs (30 second capture)...")
        device.extract_system_logs("logs/ios_syslog.txt", duration_seconds=30)
        
        print("\nExtracting crash reports...")
        device.extract_crash_reports("logs/ios_crashes/")
        
        print("\n✅ iOS log extraction complete!")
    else:
        print("❌ No iOS device connected")
        print("   Connect iPhone/iPad via USB and trust this computer")
