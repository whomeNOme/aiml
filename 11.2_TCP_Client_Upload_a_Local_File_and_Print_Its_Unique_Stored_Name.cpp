#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <string_view>

static bool sendAll(int fd, std::string_view data) {
    while (!data.empty()) {
        const ssize_t count = send(fd, data.data(), data.size(), MSG_NOSIGNAL);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) {
            std::perror("send");
            return false;
        }
        data.remove_prefix(count);
    }
    return true;
}

static bool upload(int sock, std::ifstream& file, const std::string& path) {
    const auto separator = path.find_last_of('/');
    if (!sendAll(sock, path.substr(separator == std::string::npos ? 0 : separator + 1) + '\n')) {
        return false;
    }

    char buffer[8192];
    std::size_t total = 0;
    do {
        file.read(buffer, sizeof(buffer));
        if (file.bad() || (file.fail() && !file.eof())) {
            std::cerr << "[Client] Cannot read file: " << path << '\n';
            // Reset the connection so the server does not treat a short upload as EOF.
            const linger abortUpload{1, 0};
            setsockopt(sock, SOL_SOCKET, SO_LINGER, &abortUpload, sizeof(abortUpload));
            return false;
        }
        const auto count = file.gcount();
        if (!sendAll(sock, std::string_view(buffer, count))) return false;
        total += count;
    } while (!file.eof());

    if (shutdown(sock, SHUT_WR) < 0) {
        std::perror("shutdown");
        return false;
    }
    std::string ack;
    while (ack.find('\n') == std::string::npos && ack.size() < 512) {
        const ssize_t count = recv(sock, buffer, 512 - ack.size(), 0);
        if (count < 0 && errno == EINTR) continue;
        if (count < 0) {
            std::perror("recv");
            return false;
        }
        if (count == 0) break;
        ack.append(buffer, count);
    }
    const auto newline = ack.find('\n');
    if (newline == std::string::npos) {
        std::cerr << "[Client] No complete acknowledgment from server.\n";
        return false;
    }
    ack.resize(newline);
    if (ack.rfind("File stored on server as: ", 0) != 0) {
        std::cerr << "[Server says] " << ack << '\n';
        return false;
    }
    std::cout << "[Client] File sent (" << total << " bytes).\n"
              << "[Server says] " << ack << std::endl;
    return true;
}

int main() {
    std::cout << "Enter name of the file to send: ";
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
    server.sin_port = htons(8084);
    if (connect(sock, reinterpret_cast<const sockaddr*>(&server), sizeof(server)) < 0) {
        std::perror("connect");
        close(sock);
        return 1;
    }
    const bool ok = upload(sock, file, path);
    close(sock);
    return ok ? 0 : 1;
}
