#!/usr/bin/env python3
import subprocess
import json

def get_usb_info():
    """Query USB devices and cables via system_profiler"""
    result = subprocess.run(
        ["system_profiler", "SPUSBDataType", "-json"],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)

def get_thunderbolt_info():
    """Query Thunderbolt/USB4 devices"""
    result = subprocess.run(
        ["system_profiler", "SPThunderboltDataType", "-json"],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)

def parse_usb_devices(data, depth=0):
    """Recursively parse USB device tree"""
    devices = []
    
    for key, val in data.items():
        if key == "SPUSBDataType":
            for bus in val:
                devices.extend(parse_usb_devices(bus, depth))
        elif key == "_items":
            for item in val:
                device = {
                    "name": item.get("_name", "Unknown"),
                    "manufacturer": item.get("manufacturer", "N/A"),
                    "product_id": item.get("product_id", "N/A"),
                    "vendor_id": item.get("vendor_id", "N/A"),
                    "speed": item.get("device_speed", "N/A"),
                    "serial": item.get("serial_num", "N/A"),
                    "location": item.get("location_id", "N/A"),
                    "bcd_device": item.get("bcd_device", "N/A"),  # firmware version
                }
                
                # Check for USB-C cable marker (USB PD capable)
                if "usb_power_mA" in item:
                    device["max_power_mA"] = item["usb_power_mA"]
                
                devices.append(device)
                
                # Recurse into child devices
                if "_items" in item:
                    devices.extend(parse_usb_devices({"_items": item["_items"]}, depth+1))
    
    return devices

def parse_thunderbolt_devices(data):
    """Parse Thunderbolt device info"""
    devices = []
    tb_data = data.get("SPThunderboltDataType", [])
    
    for bus in tb_data:
        for item in bus.get("_items", []):
            device = {
                "name": item.get("_name", "Unknown"),
                "device_id": item.get("device_id", "N/A"),
                "vendor_id": item.get("vendor_id", "N/A"),
                "device_revision": item.get("device_revision", "N/A"),
                "tb_speed": item.get("device_speed_tb", "N/A"),
                "link_speed": item.get("link_speed_tb", "N/A"),
                "uid": item.get("device_uid", "N/A"),
            }
            devices.append(device)
    
    return devices

def main():
    print("=" * 60)
    print("USB CABLE/DEVICE INFO")
    print("=" * 60)
    
    usb_data = get_usb_info()
    usb_devices = parse_usb_devices(usb_data)
    
    for dev in usb_devices:
        print(f"\n📎 {dev['name']}")
        print(f"   Manufacturer : {dev['manufacturer']}")
        print(f"   Vendor ID    : {dev['vendor_id']}")
        print(f"   Product ID   : {dev['product_id']}")
        print(f"   Speed        : {dev['speed']}")
        print(f"   Serial #     : {dev['serial']}")
        if "max_power_mA" in dev:
            print(f"   Max Power    : {dev['max_power_mA']} mA")
    
    print("\n" + "=" * 60)
    print("THUNDERBOLT / USB4 DEVICES")
    print("=" * 60)
    
    tb_data = get_thunderbolt_info()
    tb_devices = parse_thunderbolt_devices(tb_data)
    
    for dev in tb_devices:
        print(f"\n⚡ {dev['name']}")
        print(f"   Device ID    : {dev['device_id']}")
        print(f"   Vendor ID    : {dev['vendor_id']}")
        print(f"   Revision     : {dev['device_revision']}")
        print(f"   TB Speed     : {dev['tb_speed']}")
        print(f"   Link Speed   : {dev['link_speed']}")
        print(f"   UID          : {dev['uid']}")

if __name__ == "__main__":
    main()
