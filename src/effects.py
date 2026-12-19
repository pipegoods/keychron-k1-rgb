from pathlib import Path


def check_layout(data):
    if len(data) != 1152:
        raise ValueError("Se esperaban 18 páginas LED")
    for i, mode in enumerate((1, 2, 3, 4, 5, 6, 7, 128)):
        page = data[64 * i : 64 * (i + 1)]
        if page[0] != mode or page[-2:] != b"\xaa\x55":
            raise ValueError("Distribución LED desconocida. No se modificó el teclado.")
    if data[-2:] != b"\xaa\x55" or data[-64] not in (*range(1, 20), 128):
        raise ValueError("Modo inicial desconocido")
    return data


baseline = Path(__file__).with_name("baseline.bin")
ORIGINAL = check_layout(baseline.read_bytes()) if baseline.exists() else None
# A mode uses a 16-byte preset plus a copy in the final 64-byte page.
NAMES = dict(
    enumerate(
        (
            "Fijo",
            "Iluminar al pulsar",
            "Atenuar al pulsar",
            "Destellos",
            "Lluvia",
            "Colores aleatorios",
            "Respiración",
            "Ciclo de espectro",
            "Anillos",
            "Degradado vertical",
            "Onda arcoíris",
            "Bordes",
            "Líneas horizontales al pulsar",
            "Diagonales al pulsar",
            "Ondas al pulsar",
            "Secuencia",
            "Ola",
            "Líneas diagonales",
            "Vaivén",
        ),
        1,
    )
)
DIRECTIONS = {10: (2, 3), 11: (0, 1), 16: (0, 1), 19: (0, 1)}
MULTI = (6, 8)


def describe(data):
    p = data[-64:]
    return dict(
        mode=p[0],
        color=p[1:4].hex(),
        multi=bool(p[8]),
        level=p[9],
        speed=p[10],
        direction=p[11],
    )


def effect(data, mode, color, multi, level, speed, direction):
    if (
        mode not in NAMES
        or len(color) != 3
        or not (0 <= level <= 15 and 0 <= speed <= 15)
    ):
        raise ValueError("Parámetros LED fuera de rango")
    if direction not in DIRECTIONS.get(mode, (0,)):
        raise ValueError("Dirección no disponible")
    if mode in MULTI and not multi:
        raise ValueError("Este efecto requiere multicolor")
    a = bytearray(data)
    # Keep the original static profile, clearing the previous animation slot.
    if data != ORIGINAL and 2 <= data[-64] <= 19 and data[-50:-48] == b"\xaa\x55":
        offset = (data[-64] - 1) * 16
        a[offset : offset + 16] = ORIGINAL[offset : offset + 16]
    page = bytearray(ORIGINAL[:64])
    page[0] = mode
    page[1:4] = page[5:8] = color
    page[8:12] = bytes([int(multi), level, speed if mode != 1 else 0, direction])
    page[14:16] = b"\xaa\x55"
    if mode > 1:
        offset = (mode - 1) * 16
        a[offset : offset + 16] = page[:16]
    else:
        a[:16] = page[:16]
    a[-64:] = page
    return bytes(a)
