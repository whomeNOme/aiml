#include <arpa/inet.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>
#include <cstdio>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

using namespace std;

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

bool run_command(const string& line, const map<int, int>& clients) {
    istringstream input(line);
    string command;
    input >> command;
    if (command == "quit") return false;
    if (command == "list") {
        cout << "Active clients (" << clients.size() << "):";
        for (const auto& [id, socket] : clients) cout << ' ' << id;
        cout << endl;
    } else if (command == "send") {
        int id;
        string message;
        if (!(input >> id) || !getline(input >> ws, message) || message.empty()) {
            cout << "Usage: send <client id> <message>" << endl;
            return true;
        }
        auto selected = clients.find(id);
        if (selected == clients.end()) cout << "No active client with ID " << id << endl;
        else if (send_line(selected->second, "Server says: " + message)) {
            cout << "Message sent to Client " << id << endl;
        } else cout << "Could not send to Client " << id << endl;
    } else if (!command.empty()) cout << "Unknown command." << endl;
    return true;
}

int main() {
    int server = socket(AF_INET, SOCK_STREAM, 0);
    if (server < 0) { perror("socket"); return 1; }
    int reuse = 1;
    setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(8085);
    if (bind(server, reinterpret_cast<sockaddr*>(&address), sizeof(address)) < 0 ||
        listen(server, 10) < 0) {
        perror("bind/listen");
        close(server);
        return 1;
    }
    cout << "Listening on 127.0.0.1:8085" << endl;
    cout << "Commands: list | send <client id> <message> | quit" << endl;

    map<int, int> clients;
    int next_id = 1;
    bool running = true;
    string command;
    while (running) {
        // Wait for either an operator command, a new connection or client activity.
        vector<pollfd> ready{{STDIN_FILENO, POLLIN, 0}, {server, POLLIN, 0}};
        for (const auto& [id, socket] : clients) ready.push_back({socket, POLLIN, 0});
        if (poll(ready.data(), ready.size(), -1) < 0) { perror("poll"); break; }

        size_t i = 2;
        for (auto it = clients.begin(); it != clients.end();) {
            char ignored[256];
            if (ready[i++].revents && recv(it->second, ignored, sizeof(ignored), 0) <= 0) {
                cout << "Client " << it->first << " disconnected." << endl;
                close(it->second);
                it = clients.erase(it);
            } else ++it;
        }
        if (ready[1].revents & POLLIN) {
            int client = accept(server, nullptr, nullptr);
            if (client >= 0) {
                int id = next_id++;
                if (send_line(client, "Connected. Your client ID is " + to_string(id))) {
                    clients[id] = client;
                    cout << "Client " << id << " connected." << endl;
                } else close(client);
            }
        }
        if (ready[0].revents) {
            char buffer[1024];
            auto n = read(STDIN_FILENO, buffer, sizeof(buffer));
            if (n <= 0) break;
            for (int j = 0; j < n && running; ++j) {
                if (buffer[j] == '\n') {
                    running = run_command(command, clients);
                    command.clear();
                } else command += buffer[j];
            }
        }
    }
    for (const auto& [id, socket] : clients) close(socket);
    close(server);
}
