#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>

static bool sendAll(int fd, const char* data, std::size_t size) {
    while (size > 0) {
        const ssize_t sent = send(fd, data, size, MSG_NOSIGNAL);
        if (sent < 0 && errno == EINTR) continue;
        if (sent <= 0) {
            std::perror("send");
            return false;
        }
        data += sent;
        size -= sent;
    }
    return true;
}

int main() {
    std::cout << "Enter name of the text file to send: ";
    std::string path;
    if (!std::getline(std::cin, path)) return 1;
    std::ifstream file(path, std::ios::binary);
    if (!file) {
        std::cerr << "[Client] Cannot open file: " << path << '\n';
        return 1;
    }

    const int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock < 0) {
        std::perror("socket");
        return 1;
    }
    sockaddr_in server{};
    server.sin_family = AF_INET;
    server.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    server.sin_port = htons(8082);
    if (connect(sock, reinterpret_cast<const sockaddr*>(&server), sizeof(server)) < 0) {
        std::perror("connect");
        close(sock);
        return 1;
    }

    char buffer[8192];
    std::size_t total = 0;
    do {
        file.read(buffer, sizeof(buffer));
        if (file.bad() || (file.fail() && !file.eof())) {
            std::cerr << "[Client] Cannot read file: " << path << '\n';
            const linger abortTransfer{1, 0};
            setsockopt(sock, SOL_SOCKET, SO_LINGER, &abortTransfer, sizeof(abortTransfer));
            close(sock);
            return 1;
        }
        const auto count = file.gcount();
        if (!sendAll(sock, buffer, count)) {
            close(sock);
            return 1;
        }
        total += count;
    } while (!file.eof());
    close(sock);
    std::cout << "[Client] File '" << path << "' sent (" << total << " bytes)." << std::endl;
}
