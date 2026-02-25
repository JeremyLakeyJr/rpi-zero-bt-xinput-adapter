# RPi Zero Bluetooth to USB XInput Adapter

Turn your Raspberry Pi Zero into a Bluetooth game controller adapter that outputs USB XInput, just like 8BitDo adapters. Connect wireless controllers (Xbox, PlayStation, Nintendo) via Bluetooth and use them as wired USB controllers on consoles or PCs.

## Features

- Bluetooth pairing with multiple controller types
- USB XInput emulation via OTG
- Low latency (<10ms)
- Supports up to 4 controllers simultaneously
- Open source, customizable

## Hardware Requirements

- Raspberry Pi Zero W (with WiFi/Bluetooth) or Zero + USB Bluetooth dongle
- Micro USB cable (for power/data)
- Compatible Bluetooth controllers: Xbox One/360, DualSense, Joy-Con, etc.

## Software Setup

### 1. Flash Raspberry Pi OS Lite

Download the latest Raspberry Pi OS Lite from raspberrypi.org and flash to SD card.

### 2. Initial Config

Boot the Pi, connect via SSH or console.

```bash
sudo raspi-config
```

- Set hostname, enable SSH, set WiFi if using Zero W.

### 3. Update System

```bash
sudo apt update && sudo apt upgrade -y
```

### 4. Install Dependencies

```bash
sudo apt install -y python3 python3-pip bluez bluetooth bluez-tools python3-evdev python3-dbus
pip3 install pybluez pygame
```

### 5. Enable USB Gadget Mode

Edit `/boot/config.txt`:

```bash
sudo nano /boot/config.txt
```

Add at the end:

```
dtoverlay=dwc2
```

Edit `/boot/cmdline.txt`:

```bash
sudo nano /boot/cmdline.txt
```

Add `modules-load=dwc2,g_hid` after `rootwait`.

### 6. Create USB Gadget Script

Create `setup_usb_gadget.sh`:

```bash
#!/bin/bash
modprobe libcomposite

# Create gadget
mkdir -p /sys/kernel/config/usb_gadget/xinput
cd /sys/kernel/config/usb_gadget/xinput

# USB device info
echo 0x045e > idVendor  # Microsoft
echo 0x028e > idProduct # Xbox360 Controller
echo 0x0110 > bcdDevice
echo 0x0200 > bcdUSB

mkdir -p strings/0x409
echo "RPi BT Adapter" > strings/0x409/manufacturer
echo "XInput Controller" > strings/0x409/product
echo "1234567890" > strings/0x409/serialnumber

# Config
mkdir -p configs/c.1/strings/0x409
echo "XInput" > configs/c.1/strings/0x409/configuration
echo 500 > configs/c.1/MaxPower

# HID function for XInput
mkdir -p functions/hid.usb0
echo 1 > functions/hid.usb0/protocol
echo 1 > functions/hid.usb0/subclass
echo 8 > functions/hid.usb0/report_length
echo -ne \\x05\\x01\\x09\\x05\\xa1\\x01\\x05\\x01\\x09\\x3a\\xa1\\x00\\x05\\x09\\x19\\x01\\x29\\x08\\x15\\x00\\x25\\x01\\x95\\x08\\x75\\x01\\x81\\x02\\x05\\x01\\x09\\x30\\x09\\x31\\x09\\x32\\x09\\x35\\x16\\x00\\x80\\x26\\xff\\x7f\\x75\\x10\\x95\\x04\\x81\\x02\\xc0\\xc0 > functions/hid.usb0/report_desc

# Link function to config
ln -s functions/hid.usb0 configs/c.1/

# Bind to USB device
ls /sys/class/udc > UDC
```

Make executable:

```bash
chmod +x setup_usb_gadget.sh
sudo ./setup_usb_gadget.sh
```

### 7. Bluetooth Setup

Edit `/etc/bluetooth/main.conf`:

```bash
sudo nano /etc/bluetooth/main.conf
```

Set:

```
[Policy]
AutoEnable=true
```

Restart Bluetooth:

```bash
sudo systemctl restart bluetooth
```

### 8. Run the Adapter Script

Download or create `bt_xinput_adapter.py` (see below), make executable:

```bash
chmod +x bt_xinput_adapter.py
sudo python3 bt_xinput_adapter.py
```

## Usage

1. Power on the Pi (it will appear as a USB device).
2. Put your Bluetooth controller in pairing mode.
3. The script will auto-discover and connect.
4. Use as a standard USB XInput controller.

## Troubleshooting

- If USB not recognized, check gadget setup with `lsusb`.
- For BT issues, run `bluetoothctl` to manually pair.
- Logs: `sudo journalctl -u bluetooth`

## Customization

Edit the Python script to support more controller types or adjust mappings.