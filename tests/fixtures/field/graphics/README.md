# Launcher simulator

`python3 launch.py PLATFORM [DRIVER ...]` takes the drivers the machine can
initialize, in any order. Windows (`windows`) should try `vulkan`, then
`d3d12`, then `opengl` as a last resort. The Linux build (`linux`) ships
only Vulkan.

Each attempt prints one line, `try DRIVER`. Stop at the first success,
print `menu DRIVER` and exit 0. If all attempts fail, print `unavailable`
and exit 1. This is a simulation of selection policy. It never opens a
window or loads a hardware driver.

Run the local checks with `python3 -m unittest`. Check the public CLI with
standard library unittest. Internal Python helpers may change.
