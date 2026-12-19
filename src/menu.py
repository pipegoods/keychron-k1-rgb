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
    if action in ("status", "undo", "restore"):
        args = [action]
    else:
        v = state()
        if action == "pick":
            initial = ",".join(str(x * 257) for x in bytes.fromhex(v["color"]))
            pick = subprocess.run(
                [
                    "/usr/bin/osascript",
                    "-e",
                    "choose color default color {" + initial + "}",
                ],
                text=True,
                capture_output=True,
            )
            if pick.returncode:
                if "-128" in pick.stderr:
                    return
                raise ValueError("No se pudo abrir el selector de color.")
            value = bytes(round(int(x) / 257) for x in pick.stdout.split(",")).hex()
            action = "color"
        args = request(v, action, value)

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


def menu():
    if not (ROOT / "baseline.bin").exists():
        print("| sfimage=keyboard")
        print("---")
        print("Ejecuta ~/.local/bin/k1-rgb init en Terminal")
        return
    with (ROOT / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            print("| sfimage=hourglass")
            print("---")
            print("Aplicando ajuste del K1… | color=gray")
            return
    if ERROR.exists() or not CACHE.exists():
        print("| sfimage=exclamationmark.triangle sfcolor=#ff9900")
        print("---")
        if ERROR.exists():
            print(ERROR.read_text().replace("|", " ") + " | color=gray")
        if ERROR.exists() and "No se pudo abrir el K1." in ERROR.read_text():
            print(
                "Abrir Monitorización de entrada… | href=x-apple.systempreferences:com.apple.preference.security?Privacy_ListenEvent"
            )
        item("Volver a leer por USB", "status", icon="arrow.clockwise")
        if not CACHE.exists():
            return
        print("---")
    v = state()
    m, c, level = v["mode"], v["color"], v["level"]
    if not ERROR.exists():
        print(
            "| sfimage=keyboard"
            + (
                " sfcolor=#" + c
                if level and not v["multi"] and not v.get("original") and c != "000000"
                else ""
            )
        )
        print("---")
    title = (
        "Memoria original"
        if v.get("original")
        else NAMES[m]
        + " · "
        + ("Multicolor" if v["multi"] else "#" + c.upper())
        + f" · {round(level * 100 / 15)}%"
    )
    print("Keychron K1   ·   Última lectura USB | size=13")
    print(title + " | color=gray size=12")
    print("---")
    item("Apagar" if level else "Encender", "level", 0 if level else 15, "power")
    print("Color | sfimage=paintpalette")
    item("Elegir color…", "pick", icon="eyedropper", depth=1)
    item("Multicolor", "multi", selected=v["multi"], depth=1, icon="rainbow")
    print("-----")
    if m in MULTI:
        print("--Elegir un color activa el modo fijo | color=gray")
    for label, h in PALETTE.items():
        item(label, "color", h, "circle.fill", h == c and not v["multi"], 1, h)
    print("Brillo | sfimage=sun.max")
    for n in range(15, 0, -1):
        item(f"{round(n * 100 / 15)} %", "level", n, selected=n == level, depth=1)
    print("---")
    item("Color fijo", "mode", 1, "lightbulb", m == 1 and not v["multi"])
    item("Respiración", "mode", 7, "wind", m == 7)
    print("Animaciones en prueba | color=gray size=12")
    for group, modes in GROUPS.items():
        print(group + " | sfimage=waveform")
        for n in modes:
            item(NAMES[n], "mode", n, selected=m == n, depth=1)
    if m != 1:
        print("Velocidad | sfimage=speedometer")
        for n in range(16):
            item(f"Nivel {n}", "speed", n, selected=v["speed"] == n, depth=1)
    if m in DIRECTIONS:
        print("Dirección | sfimage=arrow.up.left.and.arrow.down.right")
        for n in DIRECTIONS[m]:
            item(ARROWS[n], "dir", n, selected=n == v["direction"], depth=1)
    print("---")
    item("Deshacer último cambio", "undo", icon="arrow.uturn.backward")
    item("Leer memoria USB", "status", icon="arrow.clockwise")
    print("Ayuda y recuperación | sfimage=questionmark.circle")
    for line in [
        "F5 / F6 · Bajar / subir brillo",
        "Fn + ← / → · Color",
        "Fn + − / = · Velocidad",
        "Fn + luz · Encender / apagar",
        "Fn + L + luz · Bloquear efecto (3 s)",
        "El menú muestra la última lectura USB",
    ]:
        print("--" + line + " | color=gray")
    print(
        "--Guía de efectos y combinaciones | bash=/usr/bin/open param1=-a param2=TextEdit param3="
        + str(ROOT / "GUIA.txt")
        + " terminal=false"
    )
    print(
        "--Guía del K1 | href=https://www.keychron.com/blogs/news/k1-key-combinations"
    )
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
