#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstring>
#include <iostream>

int fail(const char* operation, int fd) {
    std::cerr << operation << ": " << std::strerror(errno) << '\n';
    if (fd >= 0) close(fd);
    return 1;
}

int main() {
    constexpr int port = 8081;
    const int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return fail("socket", fd);

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(port);
    if (connect(fd, reinterpret_cast<const sockaddr*>(&address), sizeof(address)) < 0)
        return fail("connect", fd);

    // The server closes the connection to mark the end of the message.
    char buffer[1024];
    for (;;) {
        const ssize_t received = recv(fd, buffer, sizeof(buffer), 0);
        if (received < 0 && errno == EINTR) continue;
        if (received < 0) return fail("recv", fd);
        if (received == 0) break;
        std::cout.write(buffer, received);
    }
    std::cout << '\n';
    close(fd);
}
