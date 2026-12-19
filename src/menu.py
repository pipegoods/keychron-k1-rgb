#!/usr/bin/env python3
import fcntl
import os
import subprocess
import sys
import threading
from pathlib import Path

from effects import DIRECTIONS, MULTI, NAMES, describe

ROOT = Path(__file__).resolve().parent
ME = ROOT / "launcher"
CACHE = ROOT / "last-read.bin"
ERROR = ROOT / "menu-error.txt"
PALETTE = {
    "Rojo": "ff0000",
    "Naranja": "ff6600",
    "Ámbar": "ffb000",
    "Amarillo": "ffff00",
    "Lima": "99ff00",
    "Verde": "00ff00",
    "Menta": "00ff99",
    "Cian": "00ffff",
    "Azul cielo": "0099ff",
    "Azul": "0000ff",
    "Violeta": "8000ff",
    "Fucsia": "ff00ff",
    "Rosa": "ff3388",
    "Blanco cálido": "ffcc88",
    "Blanco": "ffffff",
}
GROUPS = {
    "Suaves": (8, 9, 10, 11),
    "Al escribir": (2, 3, 13, 14, 15),
    "Movimiento": (4, 5, 6, 12, 16, 17, 18, 19),
}
ARROWS = ["Izquierda", "Derecha", "Arriba", "Abajo"]


def state():
    a = CACHE.read_bytes()
    if a == (ROOT / "baseline.bin").read_bytes():
        return dict(
            mode=1,
            color="ff0000",
            multi=False,
            level=15,
            speed=7,
            direction=0,
            original=True,
        )
    return describe(a)


def request(v, action, value):
    m, c, multi, level, speed, d = (
        v[k] for k in ("mode", "color", "multi", "level", "speed", "direction")
    )
    if action == "mode":
        if m == 1:
            speed = 7
        m = int(value)
        multi = m in MULTI or (multi and m != 1)
        d = DIRECTIONS.get(m, (0,))[0]
    elif action == "color":
        c = value
        multi = False
        if m in MULTI:
            m = 1
    elif action == "multi":
        multi = True
    elif action == "level":
        level = int(value)
    elif action == "speed":
        speed = int(value)
    elif action == "dir":
        d = int(value)
    else:
        raise ValueError("Acción desconocida")
    if action != "level" and level == 0:
        level = 15
    return ["effect", str(m), c, str(int(multi)), str(level), str(speed), str(d)]


def perform(action, value=""):
    if action not in ("status", "restore"):
        raise ValueError("Efectos bloqueados para proteger el arranque del K4")
    args = [action]
    # A refresh on slow operations only, with no additional USB reads.
    def notify():
        subprocess.run(["/usr/bin/open", "-g", "swiftbar://refreshplugin?name=k1rgb"])

    timer = threading.Timer(0.75, notify)
    if os.getenv("SWIFTBAR"):
        timer.start()
    try:
        res = subprocess.run(
            [sys.executable, ROOT / "keychron", *args], capture_output=True, text=True
        )
    finally:
        timer.cancel()
    if res.returncode:
        if "No se pudo abrir el K1." in res.stderr:
            raise ValueError(
                "No se pudo abrir el K1. Revisa Monitorización de entrada para SwiftBar."
            )
        raise ValueError(
            res.stderr.strip().splitlines()[-1][:110]
            if res.stderr
            else "Error de conexión USB"
        )
    ERROR.unlink(missing_ok=True)


def item(label, action, value="", icon="", selected=False, depth=0, swatch=""):
    prefix = "--" * depth + ("✓  " if selected else "")
    params = f"bash={ME} param1={action} terminal=false refresh=true"
    if value != "":
        params += f" param2={value}"
    if icon:
        params += f" sfimage={icon}"
    if swatch:
        params += f" sfcolor=#{swatch}"
    print(f"{prefix}{label} | {params}")


def connection(devices):
    wireless = None
    for device in devices:
        name = str(device.get("Product", "")).strip().lower()
        bus = device.get("Transport") or ""
        if bus == "USB" and name == "k1-keyboard":
            return "USB"
        if bus.startswith("Bluetooth") and name == "keychron k4":
            wireless = "K4"
        if bus.startswith("Bluetooth") and name in {
            "keychron k1", "k1-keyboard", "keychron k1 keyboard", "keychron k1 rgb"
        }:
            wireless = wireless or "K1"
    return wireless or "offline"


def bluetooth_menu():
    import plistlib

    try:
        raw = subprocess.check_output(
            ["/usr/sbin/ioreg", "-r", "-c", "IOHIDDevice", "-d", "1", "-a"],
            timeout=3,
        )
        bus = connection(plistlib.loads(raw))
    except (OSError, subprocess.SubprocessError, ValueError, plistlib.InvalidFileException):
        bus = "unknown"
    if bus == "USB":
        return False
    print("| sfimage=keyboard")
    print("---")
    if bus in ("K1", "K4"):
        print(f"Keychron {bus} · Bluetooth")
        print("RGB desde el teclado | color=gray")
        if bus == "K4":
            print("F6 o Fn + F6   Subir brillo del teclado")
        print("Fn + ← / →   Cambiar color")
        print("Fn + tecla de luz   Encender o apagar")
        print("Control RGB por Bluetooth aún no disponible | color=gray")
        if bus == "K4":
            print("Guía del K4 | href=https://www.keychron.com/blogs/news/k4-key-combinations")
    elif bus == "unknown":
        print("No se pudo consultar la conexión")
    else:
        print("Keychron · Sin conexión")
        print("Pon el selector en BT y mantén Fn + 1 durante 3 s")
    print("Abrir Bluetooth… | href=x-apple.systempreferences:com.apple.BluetoothSettings")
    print("Actualizar conexión | refresh=true")
    return True


def menu():
    if os.getenv("SWIFTBAR") and (ROOT / "swiftbar-live").exists():
        (ROOT / "swiftbar-live").touch()
    if bluetooth_menu():
        return
    print("| sfimage=keyboard")
    print("---")
    print("Keychron · USB")
    print("Efectos bloqueados para proteger el arranque del K4 | color=orange")
    if ERROR.exists():
        print(ERROR.read_text().replace("|", " ").replace("\n", " ") + " | color=gray")
    if not (ROOT / "baseline.bin").exists():
        print("Ejecuta ~/.local/bin/k1-rgb init en Terminal")
        return
    item("Leer memoria USB", "status", icon="arrow.clockwise")
    if CACHE.exists():
        same = CACHE.read_bytes() == (ROOT / "baseline.bin").read_bytes()
        print("Última lectura USB · " + ("Coincide con el respaldo" if same else "Difiere del respaldo"))
    print("Recuperación")
    item("Restaurar memoria original", "restore", depth=1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        menu()
    else:
        try:
            with (ROOT / "menu.lock").open("a") as queue:
                fcntl.flock(queue, fcntl.LOCK_EX)
                perform(*sys.argv[1:])
        except Exception as exc:
            ERROR.write_text(str(exc).splitlines()[-1][:120])
            sys.exit(1)
