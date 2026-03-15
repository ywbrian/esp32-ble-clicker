import asyncio
import shutil
import subprocess

import pyautogui
from bleak import BleakClient, BleakScanner
from pynput.keyboard import Controller, Key

DEVICE_NAME = "Clicker"
NOTIFY_UUID = "13c0ef83-09bd-4767-97cb-ee46224ae6db"

IS_HYPRLAND = shutil.which("hyprctl") is not None
NEXT = 1
PREV = 2

keyboard = None if IS_HYPRLAND else Controller()


def send_key(direction: int):
    if IS_HYPRLAND:
        key = "right" if direction == NEXT else "left"
        subprocess.run(
            ["hyprctl", "dispatch", "sendshortcut", f",{key},"],
            stdout=subprocess.DEVNULL,
        )
    else:
        key = Key.right if direction == NEXT else Key.left
        keyboard.press(key)
        keyboard.release(key)


def handle_notification(sender, data):
    send_key(data[0])


async def main():
    print("scanning...")
    device = await BleakScanner.find_device_by_name(DEVICE_NAME)
    if not device:
        print("device not found")
        return

    async with BleakClient(device) as client:
        print(f"connected to {DEVICE_NAME}")
        await client.start_notify(NOTIFY_UUID, handle_notification)
        await asyncio.sleep(3600)


asyncio.run(main())
