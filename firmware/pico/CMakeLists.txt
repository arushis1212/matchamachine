cmake_minimum_required(VERSION 3.13)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
project(machine C CXX ASM)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
pico_sdk_init()

# Diagnostic target only. Actuator commands terminate in the simulated plant.
add_executable(machine main.cpp
  ../core/brew.cpp ../core/scale.cpp ../core/ntc.cpp
  ../../sim/machine.cpp ../../sim/kettle.cpp)
target_include_directories(machine PRIVATE .. ../../sim)
target_link_libraries(machine pico_stdlib hardware_watchdog hardware_sync)
pico_enable_stdio_uart(machine 1)
pico_enable_stdio_usb(machine 0)
pico_add_extra_outputs(machine)

# Continuous raw acquisition. No controller, simulated plant or actuator interface.
add_executable(scales scales.cpp)
target_link_libraries(scales pico_stdlib hardware_watchdog hardware_sync)
pico_enable_stdio_uart(scales 1)
pico_enable_stdio_usb(scales 0)
pico_add_extra_outputs(scales)
