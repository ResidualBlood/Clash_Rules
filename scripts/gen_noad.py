from pathlib import Path
import sys


CONFIG = Path(__file__).resolve().parent.parent / "Myself/config"
SOURCE = CONFIG / "Home.ini"
TARGET = CONFIG / "Home_NOAD.ini"
BASE_KEY = b"clash_rule_base="
BASE_IPV4 = b"/Myself/GeneralClashConfig.yml"
BASE_IPV6 = b"/Myself/GeneralClashConfig_V6.yml"
COMMAND = "python3 scripts/gen_noad.py"


def render():
    lines = SOURCE.read_bytes().splitlines(keepends=True)
    found = [i for i, line in enumerate(lines) if line.startswith(BASE_KEY)]
    if len(found) != 1 or not lines[found[0]].rstrip(b"\r\n").endswith(BASE_IPV4):
        sys.exit(
            "FAIL Home.ini: expected exactly one clash_rule_base line "
            "pointing to GeneralClashConfig.yml"
        )
    lines[found[0]] = lines[found[0]].replace(BASE_IPV4, BASE_IPV6)
    return b"".join(lines)


if __name__ == "__main__":
    expected = render()
    if "--check" not in sys.argv[1:]:
        TARGET.write_bytes(expected)
    elif not TARGET.is_file() or TARGET.read_bytes() != expected:
        sys.exit(f"FAIL Home_NOAD.ini is out of date; run: {COMMAND}")
