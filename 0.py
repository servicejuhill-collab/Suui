import os
import curses
import shutil

BASE_USB_PATH = "/media/pi"

# ---------- USB ERKENNEN ----------
def get_usb_devices():
    if not os.path.exists(BASE_USB_PATH):
        return []
    return [os.path.join(BASE_USB_PATH, d) for d in os.listdir(BASE_USB_PATH)]

# ---------- DATEIEN LISTEN ----------
def list_dir(path):
    items = os.listdir(path)
    items.sort()
    return [".."] + items

# ---------- MENU ZEICHNEN ----------
def draw_menu(stdscr, items, idx, title):
    stdscr.clear()
    stdscr.addstr(0, 0, title)

    for i, item in enumerate(items):
        prefix = "👉 " if i == idx else "   "
        stdscr.addstr(i + 2, 0, prefix + item)

    stdscr.refresh()

# ---------- USB AUSWÄHLEN ----------
def select_usb(stdscr):
    usb_devices = get_usb_devices()

    if not usb_devices:
        stdscr.clear()
        stdscr.addstr(0, 0, "❌ Kein USB Stick gefunden in /media/pi")
        stdscr.refresh()
        stdscr.getch()
        exit()

    idx = 0

    while True:
        draw_menu(stdscr, usb_devices, idx, "🧷 USB auswählen (ENTER)")

        key = stdscr.getch()

        if key == curses.KEY_UP:
            idx = (idx - 1) % len(usb_devices)

        elif key == curses.KEY_DOWN:
            idx = (idx + 1) % len(usb_devices)

        elif key in [10, curses.KEY_RIGHT]:
            return usb_devices[idx]

        elif key == 27:
            exit()

# ---------- FILE EXPLORER ----------
def file_explorer(stdscr, usb_path):
    curses.curs_set(0)

    path = os.getcwd()
    idx = 0

    while True:
        items = list_dir(path)

        stdscr.clear()
        stdscr.addstr(0, 0, f"📁 {path}")
        stdscr.addstr(1, 0, f"💾 USB: {usb_path}")
        stdscr.addstr(2, 0, "↑↓ navigieren | Enter öffnen | ← zurück | SPACE kopieren | ESC exit")

        for i, item in enumerate(items):
            prefix = "👉 " if i == idx else "   "
            full_path = os.path.join(path, item)

            if item == "..":
                line = prefix + "[Zurück]"
            elif os.path.isdir(full_path):
                line = prefix + "[DIR] " + item
            else:
                line = prefix + "      " + item

            stdscr.addstr(i + 4, 0, line)

        stdscr.refresh()

        key = stdscr.getch()
        selected = items[idx]
        full_path = os.path.join(path, selected)

        # ↓
        if key == curses.KEY_DOWN:
            idx = (idx + 1) % len(items)

        # ↑
        elif key == curses.KEY_UP:
            idx = (idx - 1) % len(items)

        # Enter / →
        elif key in [10, curses.KEY_RIGHT]:
            if selected == "..":
                path = os.path.dirname(path)
            elif os.path.isdir(full_path):
                path = full_path
            idx = 0

        # ← / Backspace
        elif key in [curses.KEY_LEFT, 127]:
            path = os.path.dirname(path)
            idx = 0

        # SPACE = kopieren
        elif key == 32:
            if selected != ".." and os.path.isfile(full_path):
                try:
                    shutil.copy2(full_path, usb_path)
                except:
                    pass

        # ESC = exit
        elif key == 27:
            break

# ---------- MAIN ----------
def main(stdscr):
    usb_path = select_usb(stdscr)
    file_explorer(stdscr, usb_path)

curses.wrapper(main)
