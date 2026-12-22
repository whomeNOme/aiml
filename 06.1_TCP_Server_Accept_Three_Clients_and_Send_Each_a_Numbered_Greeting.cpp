#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstring>
#include <iostream>
#include <string>
#include <string_view>

int fail(const char* operation, int fd) {
    std::cerr << operation << ": " << std::strerror(errno) << '\n';
    if (fd >= 0) close(fd);
    return 1;
}

bool send_message(int client, std::string_view message) {
    while (!message.empty()) {
        const ssize_t sent = send(client, message.data(), message.size(), MSG_NOSIGNAL);
        if (sent < 0 && errno == EINTR) continue;
        if (sent < 0) return false;
        message.remove_prefix(sent);
    }
    return true;
}

int main() {
    constexpr int port = 8081;
    const int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return fail("socket", fd);

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(port);
    const int reuse = 1;
    if (setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse)) < 0)
        return fail("setsockopt", fd);
    if (bind(fd, reinterpret_cast<const sockaddr*>(&address), sizeof(address)) < 0)
        return fail("bind", fd);
    constexpr int clients = 3;
    if (listen(fd, clients) < 0) return fail("listen", fd);
    std::cout << "Listening on 127.0.0.1:" << port << std::endl;

    int status = 0;
    for (int index = 1; index <= clients; ++index) {
        int client;
        do {
            client = accept(fd, nullptr, nullptr);
        } while (client < 0 && errno == EINTR);
        if (client < 0) return fail("accept", fd);

        const std::string message = "Hello Client " + std::to_string(index) + "! This message is sent from the Server.";
        if (!send_message(client, message)) {
            status = fail("send", client);
        } else {
            close(client);
            std::cout << "Sent: " << message << '\n';
        }
    }
    close(fd);
    return status;
}
