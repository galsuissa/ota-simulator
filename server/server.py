import socket
import struct

HOST = "127.0.0.1"
PORT = 5000

# Header: 1-byte type + 4-byte length, network byte order
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT) # 5 bytes 
MAX_PAYLOAD_SIZE = 16 * 1024 * 1024 # 16 MB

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

print("Server closed")