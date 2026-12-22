#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#include <cstdio>
#include <iostream>
#include <string>

using namespace std;

bool read_line(int socket, string& line) {
    line.clear();
    char c;
    while (recv(socket, &c, 1, 0) == 1) {
        if (c == '\n') return true;
        line += c;
    }
    return false;
}

bool send_line(int socket, string line) {
    line += '\n';
    size_t sent = 0;
    while (sent < line.size()) {
        auto n = send(socket, line.data() + sent, line.size() - sent, MSG_NOSIGNAL);
        if (n <= 0) return false;
        sent += n;
    }
    return true;
}

int main() {
    int client = socket(AF_INET, SOCK_STREAM, 0);
    if (client < 0) { perror("socket"); return 1; }

    sockaddr_in server{};
    server.sin_family = AF_INET;
    server.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    server.sin_port = htons(8083);
    if (connect(client, reinterpret_cast<sockaddr*>(&server), sizeof(server)) < 0) {
        perror("connect");
        close(client);
        return 1;
    }

    string line, reply;
    cout << "Enter your unique client ID: ";
    if (!getline(cin, line) || !send_line(client, line) || !read_line(client, reply)) {
        close(client);
        return 1;
    }
    cout << reply << '\n';
    if (reply.rfind("ERROR:", 0) == 0) {
        close(client);
        return 1;
    }

    while (cout << "Enter request (or exit): " && getline(cin, line)) {
        if (!send_line(client, line) || line == "exit" || !read_line(client, reply)) break;
        cout << reply << '\n';
    }
    close(client);
}
