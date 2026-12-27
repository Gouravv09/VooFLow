import keyboard

def on_hotkey():
    print("HOTKEY DETECTED", flush=True)

keyboard.add_hotkey("ctrl+alt+space", on_hotkey)

print("Listening for Ctrl + Alt + Space...", flush=True)
keyboard.wait()