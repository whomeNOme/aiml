#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#include <cstdio>
#include <iostream>

using namespace std;

int main() {
    int client = socket(AF_INET, SOCK_STREAM, 0);
    if (client < 0) { perror("socket"); return 1; }

    sockaddr_in server{};
    server.sin_family = AF_INET;
    server.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    server.sin_port = htons(8085);
    if (connect(client, reinterpret_cast<sockaddr*>(&server), sizeof(server)) < 0) {
        perror("connect");
        close(client);
        return 1;
    }

    char buffer[1024];
    ssize_t n;
    while ((n = recv(client, buffer, sizeof(buffer), 0)) > 0) {
        cout.write(buffer, n);
        cout.flush();
    }
    if (n < 0) perror("recv");
    else cout << "Server closed the connection.\n";
    close(client);
    return n < 0;
}
