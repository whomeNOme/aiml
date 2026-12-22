#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstring>
#include <iostream>
#include <sys/time.h>
#include <string>

int fail(const char* operation, int fd) {
    std::cerr << operation << ": " << std::strerror(errno) << '\n';
    if (fd >= 0) close(fd);
    return 1;
}

int main() {
    constexpr int port = 9090;
    const int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd < 0) return fail("socket", fd);

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(port);
    if (connect(fd, reinterpret_cast<const sockaddr*>(&address), sizeof(address)) < 0)
        return fail("connect", fd);

    const timeval timeout{2, 0};
    if (setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout)) < 0)
        return fail("setsockopt", fd);

    std::string message;
    char buffer[65507];
    for (;;) {
        std::cout << "Enter message (type 'exit' to quit): " << std::flush;
        if (!std::getline(std::cin, message) || message == "exit") break;

        ssize_t sent;
        do {
            sent = send(fd, message.data(), message.size(), 0);
        } while (sent < 0 && errno == EINTR);
        if (sent < 0) return fail("send", fd);

        ssize_t received;
        do {
            received = recv(fd, buffer, sizeof(buffer), 0);
        } while (received < 0 && errno == EINTR);
        if (received < 0) {
            if (errno != EAGAIN && errno != EWOULDBLOCK) return fail("recv", fd);
            std::cerr << "Timed out waiting for the server\n";
            close(fd);
            return 1;
        }
        std::cout << "Echo from server: ";
        std::cout.write(buffer, received);
        std::cout << '\n';
    }
    close(fd);
}
