import json
import re
import sys


ROUTES = ("A", "B", "C", "D", "E")


def resolve(address, route):
    label = re.search(r"\bCP (\d{5})\b", address)
    parts = [p.strip() for p in address.split(",")]
    if label:
        code = label[1]
    elif (len(parts) >= 3 and re.fullmatch(r"\d{5}", parts[-1])
          and re.search(r"\d", ",".join(parts[:-2]))
          and parts[-2].lower() not in {"", "tel", "phone"}
          and not re.search(r"\d", parts[-2])):
        code = parts[-1]
    else:
        return "local" if route in ROUTES else None
    return "local" if code.startswith(("01", "02")) else "remote"


if __name__ == "__main__":
    order, changes = map(json.loads, sys.argv[1:])
    for edit in changes:
        release = order.get("held") and edit.get("route") in ROUTES
        order.update(edit)
        if order.get("method") and "zone" not in edit and ("address" in edit or release):
            order["zone"] = resolve(order.get("address") or "", order.get("route"))
        order["held"] = bool(order.get("method") and not order.get("zone"))
    print(json.dumps(order, sort_keys=True))
