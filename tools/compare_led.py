"""Compare saved K4 LED dumps offline. No device access."""
import argparse
from pathlib import Path


def changes(before, after):
    if len(before) != 1152 or len(after) != 1152:
        raise ValueError("Ambas lecturas deben tener 1152 bytes")
    for offset, (old, new) in enumerate(zip(before, after)):
        if old != new:
            page, column = divmod(offset, 64)
            field = {0: "inicio", 62: "firma", 63: "firma"}.get(column, "dato")
            yield f"{offset:4}  página {page + 1:2} +{column:02}  {old:02X} → {new:02X}  {field}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        rows = list(changes(args.before.read_bytes(), args.after.read_bytes()))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print("\n".join(rows) or "Lecturas idénticas")
