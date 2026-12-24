#include <iostream>
#include <cstdio>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

int main() {
    // 1. Create a TCP socket
    int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock == -1) {
        perror("socket");
        return 1;
    }

    // 2. Set the server address
    sockaddr_in server_addr{}; 
    server_addr.sin_family = AF_INET; // IPv4
    server_addr.sin_port = htons(5000); // Port number
    inet_pton(AF_INET, "127.0.0.1", &server_addr.sin_addr); // Convert IP address from text to binary form

    // 3. Connect to the server
    if (connect(sock, (sockaddr*)&server_addr, sizeof(server_addr)) == -1) {
        perror("connect");
        close(sock);
        return 1;
    }

    std::cout << "Connected to server" << std::endl;

    // 4. Close the socket
    close(sock);
    return 0;
}