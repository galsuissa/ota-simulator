"""
Simple TCP server that receives messages with a 1-byte type and a 4-byte length header, followed by the payload.
The server listens on localhost:5000 and prints the received message type and length.
It handles client disconnections and rejects messages that exceed 16 MB in size.
"""

import socket
import struct

HOST = "127.0.0.1"
PORT = 5000

# Header: 1-byte type + 4-byte length, network byte order
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT) # 5 bytes 
MAX_PAYLOAD_SIZE = 16 * 1024 * 1024 # 16 MB

# Message types
MSG_GET_VERSION = 0x01
MSG_VERSION_INFO = 0x02
MSG_GET_FIRMWARE = 0x03
MSG_FIRMWARE_DATA = 0x04
MSG_ERROR = 0xFF

# Error codes
ERR_UNKNOWN_TYPE = 0x01
ERR_NO_FIRMWARE = 0x02

# Latest firmware version on the server (major, minor)
FIRMWARE_VERSION = (1, 2)

# Helper functions 
def recv_exact(sock, n):
    # Receive exactly n bytes
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data)) # Receive the remaining bytes
        if not chunk:
            raise ConnectionError("Client disconnected")
        data += chunk
    return data

# Receive a message from the socket
def recv_message(sock):
    # Read the header
    header = recv_exact(sock, HEADER_SIZE) # Read the header (5 bytes)
    # struct.unpack returns a tuple, so we unpack it into msg_type and length
    msg_type, length = struct.unpack(HEADER_FORMAT, header) # Unpack the header to get the message type and length

    # Reject messages that are too large
    if length > MAX_PAYLOAD_SIZE:
        raise ValueError(f"Payload too large: {length} bytes")

    # Read the payload
    payload = recv_exact(sock, length)
    return msg_type, payload

    # Send a message to the socket
def send_message(sock, msg_type, payload=b""): # payload defaults to empty bytes if not provided
    header = struct.pack(HEADER_FORMAT, msg_type, len(payload)) # Pack the header with the message type and payload length
    sock.sendall(header + payload) # Send the header and payload together


def handle_message(sock, msg_type, payload):
    # Reply to a message according to its type
    if msg_type == MSG_GET_VERSION:
        major, minor = FIRMWARE_VERSION # Unpack the firmware version tuple into major and minor
        send_message(sock, MSG_VERSION_INFO, bytes([major, minor])) # Send the version info as a 2-byte payload
        print(f"Sent version {major}.{minor}")
    else:
        send_message(sock, MSG_ERROR, bytes([ERR_UNKNOWN_TYPE]))
        print(f"Unknown message type 0x{msg_type:02X}, sent error")


# Main server loop
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket: # Create a TCP socket
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # Allow reuse of the address
    server_socket.bind((HOST, PORT)) 
    server_socket.listen()
    print(f"Server listening on {HOST}:{PORT}")

    client_socket, client_address = server_socket.accept()
    print(f"Connected by {client_address}")

    with client_socket:
        while True:
            try:
                msg_type, payload = recv_message(client_socket)
            except ConnectionError:
                print("Client disconnected")
                break

            print(f"Received message: type=0x{msg_type:02X}, length={len(payload)}")
            handle_message(client_socket, msg_type, payload)

print("Server closed")