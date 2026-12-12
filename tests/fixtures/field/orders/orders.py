import json
import re
import sys


def postal_zone(address):
    match = re.search(r"\bCP (\d{5})\b", address)
    if match:
        return "local" if match[1].startswith(("01", "02")) else "remote"


def patch(order, change):
    order.update(change)
    if "address" in change and "zone" not in change:
        order["zone"] = postal_zone(order["address"])
    order["held"] = bool(order["method"] and not order["zone"])


if __name__ == "__main__":
    order, changes = map(json.loads, sys.argv[1:])
    for change in changes:
        patch(order, change)
    print(json.dumps(order, sort_keys=True))
