FROM ubuntu:20.04

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    build-essential binutils ca-certificates cmake git python3 pkg-config \
    libunwind-dev libboost-dev zlib1g-dev libsnappy-dev liblz4-dev libconfig++-dev \
    && rm -rf /var/lib/apt/lists/*

ENV SCARAB_ENABLE_PT_MEMTRACE=1
WORKDIR /work
