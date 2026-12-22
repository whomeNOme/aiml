#include <arpa/inet.h>
#include <fcntl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <unistd.h>

#include <algorithm>
#include <atomic>
#include <cerrno>
#include <cstdio>
#include <iostream>
#include <string>
#include <string_view>
#include <system_error>
#include <thread>

static std::atomic<unsigned long long> nextId{1};

static ssize_t receive(int fd, char* buffer, std::size_t size) {
    ssize_t count;
    do {
        count = recv(fd, buffer, size, 0);
    } while (count < 0 && errno == EINTR);
    if (count < 0) std::perror("recv");
    return count;
}

static bool writeFile(int fd, std::string_view data) {
    while (!data.empty()) {
        const ssize_t count = write(fd, data.data(), data.size());
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) {
            std::perror("Writing upload");
            return false;
        }
        data.remove_prefix(count);
    }
    return true;
}

static void reply(int client, std::string_view message) {
    while (!message.empty()) {
        const ssize_t count = send(client, message.data(), message.size(), MSG_NOSIGNAL);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) {
            std::perror("send");
            return;
        }
        message.remove_prefix(count);
    }
}

static void receiveUpload(int client, int directory) {
    constexpr std::size_t maxHeader = 4096;
    char buffer[8192];
    std::string filename;
    std::string_view firstPayload;
    while (true) {
        const ssize_t count = receive(client, buffer, sizeof(buffer));
        if (count <= 0) return;
        const std::string_view chunk(buffer, count);
        const auto newline = chunk.find('\n');
        const auto part = chunk.substr(0, newline);
        if (part.size() > maxHeader - filename.size()) {
            reply(client, "ERROR: Filename is too long.\n");
            return;
        }
        filename.append(part);
        if (newline != std::string_view::npos) {
            firstPayload = chunk.substr(newline + 1);
            break;
        }
    }
    const auto separator = filename.find_last_of("/\\");
    if (separator != std::string::npos) filename.erase(0, separator + 1);
    const bool hasControl = std::any_of(filename.begin(), filename.end(), [](unsigned char c) {
        return c < ' ' || c == 127;
    });
    if (filename.empty() || filename == "." || filename == ".." || hasControl) {
        reply(client, "ERROR: Invalid filename.\n");
        return;
    }

    // Leave room for the client ID prefix within Linux's 255-byte filename limit.
    if (filename.size() > 228) filename.resize(228);
    std::string stored;
    int file;
    do {
        stored = "client" + std::to_string(nextId.fetch_add(1, std::memory_order_relaxed)) +
                 "_" + filename;
        file = openat(directory, stored.c_str(), O_WRONLY | O_CREAT | O_EXCL, 0600);
    } while (file < 0 && errno == EEXIST);
    if (file < 0) {
        std::perror("Creating upload");
        reply(client, "ERROR: Cannot create destination file.\n");
        return;
    }

    bool ok = writeFile(file, firstPayload);
    while (ok) {
        const ssize_t count = receive(client, buffer, sizeof(buffer));
        if (count == 0) break;
        ok = count > 0 && writeFile(file, std::string_view(buffer, count));
    }
    if (close(file) < 0) {
        std::perror("Closing upload");
        ok = false;
    }
    if (!ok) {
        if (unlinkat(directory, stored.c_str(), 0) < 0) std::perror("Removing incomplete upload");
        reply(client, "ERROR: Upload did not complete.\n");
        return;
    }

    const std::string path = "received_files/" + stored;
    std::cout << ("[Server] File saved as " + path + '\n') << std::flush;
    reply(client, "File stored on server as: " + path + '\n');
}

int main() {
    if (mkdir("received_files", 0700) < 0 && errno != EEXIST) {
        std::perror("mkdir received_files");
        return 1;
    }
    const int directory = open("received_files", O_RDONLY | O_DIRECTORY | O_NOFOLLOW);
    if (directory < 0) {
        std::perror("open received_files");
        return 1;
    }

    constexpr int port = 8084;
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
        listen(listener, 10) < 0) {
        std::perror("Starting TCP server");
        return 1;
    }
    std::cout << "[Server] Listening on port " << port << std::endl;

    while (true) {
        const int client = accept(listener, nullptr, nullptr);
        if (client < 0) {
            if (errno == EINTR) continue;
            std::perror("accept");
            return 1;
        }
        try {
            std::thread([client, directory] {
                receiveUpload(client, directory);
                close(client);
            }).detach();
        } catch (const std::system_error& error) {
            std::cerr << "Cannot start upload worker: " << error.what() << '\n';
            close(client);
        }
    }
}
