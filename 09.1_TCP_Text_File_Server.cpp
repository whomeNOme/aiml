#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstdio>
#include <fstream>
#include <iostream>

int main() {
    constexpr int port = 8082;
    const int listener = socket(AF_INET, SOCK_STREAM, 0);
    if (listener < 0) {
        std::perror("socket");
        return 1;
    }

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(port);
    const int reuse = 1;
    if (setsockopt(listener, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse)) < 0 ||
        bind(listener, reinterpret_cast<const sockaddr*>(&address), sizeof(address)) < 0 ||
        listen(listener, 1) < 0) {
        std::perror("Starting TCP server");
        close(listener);
        return 1;
    }
    std::cout << "[Server] Listening on port " << port << std::endl;

    int client;
    do {
        client = accept(listener, nullptr, nullptr);
    } while (client < 0 && errno == EINTR);
    if (client < 0) std::perror("accept");
    close(listener);
    if (client < 0) return 1;

    std::ofstream out("server_copy.txt", std::ios::binary);
    if (!out) {
        std::cerr << "Cannot open server_copy.txt for writing.\n";
        close(client);
        return 1;
    }

    std::cout << "[Server] File content:\n";
    char buffer[8192];
    while (true) {
        const ssize_t count = recv(client, buffer, sizeof(buffer), 0);
        if (count == 0) break;
        if (count < 0) {
            if (errno == EINTR) continue;
            std::perror("recv");
            close(client);
            return 1;
        }
        if (!out.write(buffer, count)) break;
        std::cout.write(buffer, count);
    }
    close(client);
    out.close();
    if (!out) {
        std::cerr << "Cannot write server_copy.txt.\n";
        return 1;
    }
    std::cout << "\n[Server] File saved as server_copy.txt" << std::endl;
}
