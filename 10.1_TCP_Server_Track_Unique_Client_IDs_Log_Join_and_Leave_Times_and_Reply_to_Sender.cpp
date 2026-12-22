#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#include <cstdio>
#include <ctime>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

using namespace std;

struct Session {
    string id, joined, left;
};
vector<Session> sessions;
mutex session_mutex;

string timestamp() {
    time_t now = time(nullptr);
    tm local{};
    localtime_r(&now, &local);
    char text[20];
    strftime(text, sizeof(text), "%Y-%m-%d %H:%M:%S", &local);
    return text;
}

// A newline ends a message; TCP does not preserve message boundaries.
bool read_line(int socket, string& line) {
    line.clear();
    char c;
    while (line.size() < 4096 && recv(socket, &c, 1, 0) == 1) {
        if (c == '\n') return true;
        if (c != '\r') line += c;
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

void handle_client(int socket) {
    string id;
    if (!read_line(socket, id) || id.empty()) {
        close(socket);
        return;
    }

    const string joined = timestamp();
    size_t index;
    {
        lock_guard<mutex> lock(session_mutex);
        // Claim the ID and record the join together to prevent duplicate active IDs.
        index = sessions.size();
        for (const auto& session : sessions) {
            if (session.id == id && session.left.empty()) {
                index = string::npos;
                break;
            }
        }
        if (index != string::npos) {
            sessions.push_back({id, joined, ""});
            cout << "[JOIN] " << id << " at " << joined << endl;
        }
    }
    if (index == string::npos) {
        send_line(socket, "ERROR: Client ID '" + id + "' is already in use.");
        close(socket);
        return;
    }

    if (send_line(socket, "WELCOME " + id + "! You joined at " + joined)) {
        string request;
        while (read_line(socket, request) && request != "exit") {
            if (!send_line(socket, "Server -> " + id + ": '" + request + "' received (" +
                                   to_string(request.size()) + " bytes)")) break;
        }
    }
    {
        lock_guard<mutex> lock(session_mutex);
        sessions[index].left = timestamp();
        cout << "[LEAVE] " << id << " at " << sessions[index].left << endl;
    }
    close(socket);
}

int main() {
    int server = socket(AF_INET, SOCK_STREAM, 0);
    if (server < 0) { perror("socket"); return 1; }
    int reuse = 1;
    setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(8083);
    if (bind(server, reinterpret_cast<sockaddr*>(&address), sizeof(address)) < 0 ||
        listen(server, 10) < 0) {
        perror("bind/listen");
        close(server);
        return 1;
    }
    cout << "Listening on 127.0.0.1:8083 (Ctrl+C to stop)" << endl;
    while (true) {
        int client = accept(server, nullptr, nullptr);
        if (client >= 0) thread(handle_client, client).detach();
        else perror("accept");
    }
}
