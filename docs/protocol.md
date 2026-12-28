# OTA Simulator Protocol

Version 1 of the protocol between the server and the devices.

## Transport

- TCP, server listens on port 5000.
- The device opens the connection, sends requests, and closes the connection when done.

## Message Format

Every message has a fixed 5-byte header followed by a payload:

| Field   | Size    | Description                                   |
|---------|---------|-----------------------------------------------|
| type    | 1 byte  | Message type (see table below)                |
| length  | 4 bytes | Payload size in bytes, unsigned, big-endian   |
| payload | length  | Message content (may be empty)                |

- All multi-byte numbers are big-endian (network byte order).
- Maximum payload size: 16 MB. A receiver that gets a larger length closes the connection.

## Message Types

| Type | Name          | Direction       | Payload                        |
|------|---------------|-----------------|--------------------------------|
| 0x01 | GET_VERSION   | Device → Server | Empty                          |
| 0x02 | VERSION_INFO  | Server → Device | 2 bytes: major, minor          |
| 0x03 | GET_FIRMWARE  | Device → Server | Empty                          |
| 0x04 | FIRMWARE_DATA | Server → Device | The firmware file bytes        |
| 0xFF | ERROR         | Server → Device | 1 byte: error code             |

## Error Codes

| Code | Meaning                  |
|------|--------------------------|
| 0x01 | Unknown message type     |
| 0x02 | No firmware available    |

## Update Flow

1. Device sends `GET_VERSION`.
2. Server replies with `VERSION_INFO`.
3. Device compares the version with its own. If the server's version is newer, it sends `GET_FIRMWARE`.
4. Server replies with `FIRMWARE_DATA`.
5. Device saves the file, updates its version, and closes the connection.

## Examples

`GET_VERSION` (no payload):

    01 00 00 00 00

`VERSION_INFO` for version 1.2:

    02 00 00 00 02 01 02

`ERROR` with code "No firmware available":

    FF 00 00 00 01 02