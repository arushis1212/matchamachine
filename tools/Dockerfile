# Compilers for the Pico (ARM, with the Pico SDK) and for the browser (WebAssembly, clang + wasi-libc).
#   docker build -t matcha-build tools
FROM debian:trixie-slim

ARG PICO_SDK_VERSION=2.3.1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates git make cmake ninja-build python3 g++ \
      gcc-arm-none-eabi libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib \
      clang lld llvm wasi-libc libc++-dev-wasm32 libclang-rt-19-dev-wasm32 \
 && rm -rf /var/lib/apt/lists/*

RUN git clone --depth 1 --branch ${PICO_SDK_VERSION} https://github.com/raspberrypi/pico-sdk.git /opt/pico-sdk \
 && git -C /opt/pico-sdk submodule update --init --depth 1 lib/tinyusb

ENV PICO_SDK_PATH=/opt/pico-sdk
