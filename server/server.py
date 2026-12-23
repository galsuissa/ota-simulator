import socket

HOST = "127.0.0.1"
PORT = 5000

# 1. Create a TCP socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:

    # 2. Allow reusing the port after restart
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # 3. Bind the socket to an IP address and port
    server_socket.bind((HOST, PORT))

    # 4. Start listening for incoming connections
    server_socket.listen()
    print(f"Server listening on {HOST}:{PORT}")

    # 5. Wait for a client connection
    client_socket, client_address = server_socket.accept()
    print(f"Connected by {client_address}")

    with client_socket:
        while True:
            # 6. Receive data from the client
            data = client_socket.recv(1024)

            # 7. Empty data means the client disconnected
            if not data:
                print("Client disconnected")
                break

            print(f"Received {len(data)} bytes: {data!r}")

            # 8. Echo the data back to the client
            client_socket.sendall(data)

print("Server closed")