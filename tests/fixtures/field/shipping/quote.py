import re
import sys


def quote(address, postal=None):
    if postal is None:
        match = re.search(r"\bZIP (\d{5})\b", address)
        if not match:
            return "manual"
        postal = match[1]
    return "free" if postal.startswith("01") else "standard"


def main(channel, address, postal=None):
    if channel == "staff":
        return quote(address)
    return quote(address)


if __name__ == "__main__":
    print(main(*sys.argv[1:]))
