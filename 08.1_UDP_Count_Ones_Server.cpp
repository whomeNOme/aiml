#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstring>
#include <iostream>
#include <string>

int fail(const char* operation, int fd) {
    std::cerr << operation << ": " << std::strerror(errno) << '\n';
    if (fd >= 0) close(fd);
    return 1;
}

int main() {
    constexpr int port = 9091;
    const int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd < 0) return fail("socket", fd);

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(port);
    if (bind(fd, reinterpret_cast<const sockaddr*>(&address), sizeof(address)) < 0)
        return fail("bind", fd);
    std::cout << "Listening on 127.0.0.1:" << port << std::endl;

    char buffer[65507]; // Maximum IPv4 UDP payload.
    for (;;) {
        sockaddr_in peer{};
        socklen_t peer_size = sizeof(peer);
        const ssize_t received = recvfrom(fd, buffer, sizeof(buffer), 0,
                                          reinterpret_cast<sockaddr*>(&peer), &peer_size);
        if (received < 0 && errno == EINTR) continue;
        if (received < 0) return fail("recvfrom", fd);

        int ones = 0;
        bool valid = received != 0;
        for (ssize_t i = 0; i < received; ++i) {
            if (buffer[i] == '1') ++ones;
            else if (buffer[i] != '0') {
                valid = false;
                break;
            }
        }
        const std::string reply = valid ? "Number of ones = " + std::to_string(ones)
                                        : "Invalid binary message";

        ssize_t sent;
        do {
            sent = sendto(fd, reply.data(), reply.size(), 0,
                          reinterpret_cast<const sockaddr*>(&peer), peer_size);
        } while (sent < 0 && errno == EINTR);
        if (sent < 0) return fail("sendto", fd);
    }
}
