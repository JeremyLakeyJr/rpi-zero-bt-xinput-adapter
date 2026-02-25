#!/usr/bin/env python3
"""
RPi Zero Bluetooth to USB XInput Adapter
Translates Bluetooth controller inputs to USB XInput protocol
"""

import asyncio
import evdev
import struct
from evdev import InputDevice, categorize, ecodes
from bleak import BleakScanner, BleakClient
import time
import os

# USB HID report descriptor for XInput (simplified)
XINPUT_REPORT = b'\x00\x14\x00\x00\x00\x00\x00\x00'

class BTtoXInput:
    def __init__(self):
        self.bt_device = None
        self.usb_device = None
        self.running = False

    async def scan_for_controller(self):
        print("Scanning for Bluetooth controllers...")
        devices = await BleakScanner.discover()
        for device in devices:
            if "controller" in device.name.lower() or "xbox" in device.name.lower() or "dual" in device.name.lower():
                print(f"Found: {device.name} ({device.address})")
                return device
        return None

    async def connect_controller(self, device):
        print(f"Connecting to {device.name}...")
        client = BleakClient(device.address)
        await client.connect()
        print("Connected!")
        return client

    def setup_usb_gadget(self):
        # This would interface with the HID gadget
        # For simplicity, we'll use uinput to create a virtual device
        try:
            from evdev import UInput, ecodes as e
            cap = {
                e.EV_KEY: [e.BTN_A, e.BTN_B, e.BTN_X, e.BTN_Y, e.BTN_START, e.BTN_SELECT],
                e.EV_ABS: [
                    (e.ABS_X, (-32767, 32767, 0, 0)),
                    (e.ABS_Y, (-32767, 32767, 0, 0)),
                    (e.ABS_RX, (-32767, 32767, 0, 0)),
                    (e.ABS_RY, (-32767, 32767, 0, 0)),
                    (e.ABS_Z, (0, 255, 0, 0)),
                    (e.ABS_RZ, (0, 255, 0, 0)),
                ]
            }
            self.usb_device = UInput(cap, name="RPi BT XInput", vendor=0x045e, product=0x028e)
            print("USB XInput device created")
        except Exception as e:
            print(f"Failed to create USB device: {e}")

    def map_bt_to_xinput(self, bt_event):
        # Map Bluetooth events to XInput
        # This is a simplified mapping - you'd need to handle specific controller protocols
        if bt_event.type == ecodes.EV_KEY:
            if bt_event.code == ecodes.BTN_A:
                self.usb_device.write(ecodes.EV_KEY, ecodes.BTN_A, bt_event.value)
            # Add more mappings...
        elif bt_event.type == ecodes.EV_ABS:
            if bt_event.code == ecodes.ABS_X:
                self.usb_device.write(ecodes.EV_ABS, ecodes.ABS_X, bt_event.value)
            # Add more...

    async def run(self):
        self.setup_usb_gadget()

        while True:
            controller = await self.scan_for_controller()
            if controller:
                client = await self.connect_controller(controller)

                # In a real implementation, you'd set up GATT notifications
                # and map the received data to XInput reports

                print("Adapter running... Press Ctrl+C to stop")
                try:
                    while client.is_connected:
                        await asyncio.sleep(0.1)
                        # Simulate reading BT data and mapping
                        # This is placeholder - real implementation needs BT protocol handling
                except KeyboardInterrupt:
                    break
                finally:
                    await client.disconnect()
            else:
                print("No controller found, retrying in 5s...")
                await asyncio.sleep(5)

if __name__ == "__main__":
    adapter = BTtoXInput()
    asyncio.run(adapter.run())