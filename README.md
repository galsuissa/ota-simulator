# OTA Simulator

A simulation of an Over-The-Air (OTA) firmware update system.
A central server written in Python distributes new firmware versions over TCP
to multiple simulated devices written in C++, running on Linux.

> 🚧 Work in progress — built step by step as a learning project.

## Architecture

- **Server (Python):** holds the latest firmware image and serves update requests from multiple devices concurrently.
- **Device (C++):** connects to the server, checks for a newer version, downloads it and "installs" it locally.