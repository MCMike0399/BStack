import sys


def launch(platform, available):
    drivers = ["vulkan"]
    if platform == "windows":
        drivers.append("d3d12")
    for driver in drivers:
        print("try", driver)
        if driver in available:
            print("menu", driver)
            return 0
    print("unavailable")
    return 1


if __name__ == "__main__":
    sys.exit(launch(sys.argv[1], sys.argv[2:]))
