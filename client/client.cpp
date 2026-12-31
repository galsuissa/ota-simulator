#include <iostream>
#include <cstdio>
#include <cstdint>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>


// Send exactly len bytes
bool send_all(int sock, const uint8_t* data, size_t len) {
    size_t total = 0;
    while (total < len) {
        ssize_t sent = send(sock, data + total, len - total, 0);
        if (sent <= 0) {
            return false;
        }
        total += sent;
    }
    return true;
}

// Receive exactly len bytes
bool recv_exact(int sock, uint8_t* buffer, size_t len) {
    size_t total = 0; // Total bytes received
    while (total < len) {
        ssize_t received = recv(sock, buffer + total, len - total, 0); // Receive data from the socket
        if (received <= 0) {
            return false;
        }
        total += received;
    }
    return true;
}

int main() {
    // 1. Create a TCP socket
    int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock == -1) {
        perror("socket");
        return 1;
    }

    // 2. Set the server address
    sockaddr_in server_addr{};
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(5000);
    inet_pton(AF_INET, "127.0.0.1", &server_addr.sin_addr);

    // 3. Connect to the server
    if (connect(sock, (sockaddr*)&server_addr, sizeof(server_addr)) == -1) {
        perror("connect");
        close(sock);
        return 1;
    }
    std::cout << "Connected to server" << std::endl;

    // 4. Send GET_VERSION (type 0x01, length 0)
    uint8_t request[5] = {0x01, 0x00, 0x00, 0x00, 0x00};
    if (!send_all(sock, request, sizeof(request))) {
        std::cerr << "Failed to send request" << std::endl;
        close(sock);
        return 1;
    }

    // 5. Receive the reply (VERSION_INFO is 7 bytes)
    uint8_t reply[7];
    if (!recv_exact(sock, reply, sizeof(reply))) {
        std::cerr << "Failed to receive reply" << std::endl;
        close(sock);
        return 1;
    }

    // 6. Print the reply bytes in hex
    printf("Received:");
    for (uint8_t b : reply) {
        printf(" %02x", b);
    }
    printf("\n");

    // 7. Close the socket
    close(sock);
    return 0;
}