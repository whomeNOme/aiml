# Computer Networks Lab Guide — Labs 01–12

Start with **what goes into the program and what comes out**. Labs 01–04 transform data locally. Labs 05–12 pass bytes between programs. Read the shared C++ and socket sections once; each lab then explains what it adds, which file does what, and what to type.

## Compile and run

Use Linux or WSL with `g++`. The network examples use Linux/POSIX socket headers, not native Windows Winsock. Open a terminal in the extracted folder. Every `.cpp` has its own `main`, so compile **one file at a time**. For example:

```bash
g++ -std=c++17 -Wall -Wextra -pthread 01_Caesar*.cpp -o caesar
./caesar
```

For labs with two files, `.1` is the server and `.2` is the client. Compile both, run the server first, then run the client in another terminal. For several clients, run the **same client executable** in several terminals. Here is Lab 07:

```bash
g++ -std=c++17 -Wall -Wextra -pthread 07.1_*.cpp -o server07
g++ -std=c++17 -Wall -Wextra -pthread 07.2_*.cpp -o client07
```

Run `./server07` in terminal 1, wait for `Listening`, then run `./client07` in terminal 2. A server sitting at `Listening` is waiting for a connection or datagram. Stop a server that keeps listening with `Ctrl+C`; in Lab 12, `quit` also closes the open client connections. All server/client pairs here use IPv4 loopback (`127.0.0.1`): same computer, separate processes.

The sample file [`1000_salar_are_less_then_1_murtaza.txt`](1000_salar_are_less_then_1_murtaza.txt) contains exactly `its true` (8 bytes, no trailing newline). It is input for Labs 09 and 11, not a source file. Relative paths are resolved from the working directory of the program using them.

## Shared C++ vocabulary

| What you see | What it means here |
|---|---|
| `#include <...>`, `main`, `std::`, `using namespace std;` | A header declares things the file uses. Execution begins at `main`. `std::` selects the standard library namespace; a `using` directive makes its names available without the prefix. |
| `int`, `char`, `bool`, `void`; `true` and `false` | Integer, character, true/false value, and no returned value. A `char` like `'1'` is not the integer `1`. `return 1` in `main` reports failure; reaching its end means success. |
| `size_t`, `ssize_t`, `socklen_t`, `unsigned long long` | Nonnegative sizes/indices, signed I/O byte counts (including `-1` errors), the address-length type, and a large nonnegative integer type used for file IDs. |
| `const`, `constexpr`, `auto`, `static` | Do not modify through this name; value can be evaluated at compile time; infer the type; for file-scope helpers in these sources, keep the name local to that source file. |
| `T&`, `const T&`, `T*`, `&value`, `nullptr` | A reference names the original object; a const reference reads it without copying. A pointer stores an address, `&value` takes that address, and `nullptr` means there is no address to pass. |
| `struct`, `class`, `public:`, `explicit`, method `const` | Bundle related fields or methods. `struct` members default to public; `class` members default to private. `public:` opens access; `explicit` prevents an accidental implicit conversion via the constructor; a trailing `const` method does not modify the object’s ordinary fields. |
| `{}`, `buffer[i]`, `sizeof(buffer)`, `.`, `->` | `{}` initializes the fields here to zero; `[]` uses a zero-based index; `sizeof` gets the array’s capacity in bytes; dot accesses a member and arrow accesses a member through a pointer or iterator. |
| `if`, `else`, `for`, `while`, `do … while`, `break`, `continue`, `return` | Choose a branch, repeat work, or exit. A `do` loop runs its body at least once. `break` ends the loop; `continue` skips to the next iteration; `return` leaves the function. `for (char& c : text)` visits each character by reference. |
| `=`, `==`, `!=`, `!`, `&&`, `\|\|`, `condition ? x : y` | Assign; compare equal or not equal; negate; logical AND/OR; choose one of two values. `&&` stops on false, `\|\|` on true, so a guard can prevent the next operation from running. |
| `++i`, `i++`, `+=`, `-=`, `%`, `a \| b`, `a & b` | Increment and use the new or old value; add/append or subtract in place; take the remainder. Bitwise `\|` combines independent flags and bitwise `&` checks a flag, unlike logical OR and AND. |
| `cin >> x`, `getline(cin, line)`, `cout <<`, `cerr <<` | Read a whitespace-separated token; read a whole line including spaces but not its newline; print normal output; print diagnostics. In a stream condition, a failed read is false. `\n` inserts a newline, `endl` adds one and flushes, and `flush` flushes without adding one. |
| `string`, `string_view`, `.data()`, `.c_str()`, `.size()` | An owned string vs a view into existing bytes. `.data()` points at those bytes; `.c_str()` gives a NUL-terminated string to a C API expecting one; `.size()` counts bytes for these strings. Pass length separately for network data, which can contain NUL bytes. |
| `empty`, `front`, `back`, `append`, `resize`, `reserve`, `remove_prefix` | Check emptiness, access the first/last element, append, change length, reserve capacity without changing length, or advance the start of a `string_view` without copying bytes. A view must not outlive the bytes it refers to. |
| `find`, `rfind`, `find_last_of`, `find_first_not_of`, `substr`, `npos` | Search forward, search backward or check a prefix with `rfind(value, 0)`, find the last matching character, find the first disallowed character, take a slice, and mark “not found.” `begin()` and `end()` delimit a range; `end()` is one past the last item. |
| `array<T,N>`, `vector<T>`, `map<K,V>`, `auto& [id, socket]` | Fixed-size storage, a growable sequence, key → value lookup, and structured binding (give each part of a pair its own name). `push_back` appends to a sequence; `find` and `erase` look up/remove entries in a map. |
| `[](char c) { … }`, `[&]`, `[client, directory]`, `all_of`, `any_of` | A lambda is a small function written in place. It can capture nothing, refer to outside variables, or copy named variables. `all_of` needs all elements to pass; `any_of` needs at least one. |
| `istringstream`, `peek`, `ws`, `char_traits<char>::eof()` | Read tokens from a string as if it were input; inspect the next character without consuming it; skip leading whitespace; compare with the end-of-input marker. `to_string` does the reverse for a number → string. |
| `ifstream`, `ofstream`, `ios::binary`, `.read()`, `.gcount()`, `.write()` | Open a file for input/output, preserve raw bytes in file I/O, request bytes, ask how many were actually read, or write exactly a given byte count. An exhausted file can return a short final chunk. |
| `try`, `catch`, `system_error` | Run code that can throw and handle a reported system failure; Lab 11 catches a failure to create a worker thread. |

The main headers follow the same split: `<iostream>` for terminal I/O; `<sstream>` for token parsing; `<string>`, `<string_view>`, `<array>`, `<vector>`, and `<map>` for data; `<algorithm>` and `<utility>` for checks and swaps; `<fstream>` for files; `<thread>`, `<mutex>`, and `<atomic>` for concurrency; `<ctime>` for timestamps. The socket calls and system constants come from headers such as `<sys/socket.h>`, `<arpa/inet.h>`, `<unistd.h>`, `<sys/time.h>`, `<poll.h>`, `<fcntl.h>` and `<sys/stat.h>`. `<cerrno>`, `<cstring>`, and `<cstdio>` provide error handling used by the examples.

## Shared networking vocabulary

A socket is a communication endpoint. Its **file descriptor** (`fd`) is the integer handle returned by Linux. The IP address identifies the host side; the port selects the program endpoint on that host. A client can send first, receive first, or only receive: **“client” names the side that initiates contact, not the direction of the message**.

| API or constant | What it does and why |
|---|---|
| `socket(AF_INET, SOCK_STREAM, 0)` | Create an IPv4 TCP socket. `0` chooses the default protocol for that family and socket type. `SOCK_DGRAM` instead selects UDP. |
| `sockaddr_in`, `sin_family`, `sin_addr.s_addr`, `sin_port` | IPv4 address structure: family, address, and port. `htonl(INADDR_LOOPBACK)` puts the loopback address in network byte order; `htons(port)` does the same for the 16-bit port. |
| `reinterpret_cast<sockaddr*>(&address)`, `sizeof(address)` | The POSIX API takes a pointer to a generic address structure plus its actual size; the cast does not convert the address bytes. `socklen_t` is used when that length can be returned through a pointer. |
| `bind`, `listen`, `accept`, `connect` | `bind` assigns a local address/port. TCP `listen` starts queueing pending connections; the backlog is not a lifetime client cap. `accept` gives the server a **new connected descriptor** and leaves the listener free to accept more. A TCP client uses `connect` to establish the connection. |
| `send`, `recv`, `sendto`, `recvfrom` | `send`/`recv` work on a connected socket; UDP can also use them after choosing a peer with `connect` (no TCP handshake). `sendto` names the destination per datagram; `recvfrom` can report the sender address so a UDP server can reply. |
| `SO_REUSEADDR`, `SOL_SOCKET`, `setsockopt` | Set an option at socket level. `SO_REUSEADDR` helps the TCP server rebind after restart; it does not let two normal listeners use the same address and port at once. |
| byte count, `EOF`, `close`, `shutdown(fd, SHUT_WR)` | I/O reports the actual byte count. For TCP, `recv == 0` is the peer’s end of stream; for UDP, it can mean an empty datagram. `close` releases the descriptor; `SHUT_WR` ends outgoing TCP bytes while leaving incoming replies readable. |
| `errno`, `EINTR`, `EAGAIN`, `EWOULDBLOCK`, `perror`, `strerror` | After a failed system call, `errno` explains why. An interrupted call (`EINTR`) can be retried by the loops that handle it. `EAGAIN`/`EWOULDBLOCK` represent receiving nothing before the UDP clients' timeout here. `perror` prints the error; `strerror` turns its number into text. |
| `SO_RCVTIMEO`, `timeval`, `MSG_NOSIGNAL` | UDP clients set a receive deadline using seconds and microseconds (`{2, 0}` is two seconds). TCP sends use `MSG_NOSIGNAL` so a failed write to a closed peer is reported as an error rather than terminating the process with `SIGPIPE`. |
| `thread(...).detach()`, `mutex`, `lock_guard`, `atomic` | Run work in another thread without waiting to join it; lock a shared data structure; release the lock automatically when its scope ends; update a shared counter indivisibly. Atomic IDs do not replace a lock for compound changes to a container. |

**TCP is an ordered byte stream.** A single `send` can take only part of the buffer; the send loops advance by the number actually sent. One `recv` can get part of a message or several pieces together. These labs deliberately mark the end with a **newline** (one logical text line) or **stream EOF** (one complete file or greeting). **UDP preserves datagram boundaries**, but it does not guarantee delivery, order, or a reply. The timeout avoids waiting forever.

**Quick check:** If a TCP server sends `Hello` once, must the client receive all five bytes in one call? No. It must keep reading until the protocol says the message is complete.

## Lab 01 — Caesar Cipher

[Source: fixed-shift encryption and decryption](01_Caesar_Cipher_Encrypt_and_Decrypt_Text_with_a_Fixed_Letter_Shift.cpp)

1. `getline` reads the plaintext, including spaces. The key token is parsed as an integer with `istringstream`; `peek()` checks that the token has no leftover characters.
2. On this lab platform, subtracting `'A'` or `'a'` converts an English letter into an index `0`–`25`. The expression `(index + shift) % 26` wraps past `Z`/`z`; adding the matching base restores the case. Nonletters never enter either branch.
3. `(shift % 26 + 26) % 26` puts negative or large shifts in `0`–`25`. `char&` changes the original character. To undo the shift, the code applies `(26 - shift) % 26`.

**Try:** text `Abc, Xyz!`, key `4` → `Efg, Bcd!` → `Abc, Xyz!`. **Viva:** Why two bases? Uppercase and lowercase each have a different starting character. This is a historical classroom cipher, not modern data protection.

## Lab 02 — Vigenère Cipher

[Source: repeating-keyword encryption and decryption](02_Vigenere_Cipher_Encrypt_and_Decrypt_Text_with_a_Repeating_Keyword.cpp)

1. Reuse the Caesar shift, but get a different shift for each letter from the keyword: `A/a = 0`, `B/b = 1`, …, `Z/z = 25`. `letter_base` returns `'\0'` for a nonletter; `all_of` plus a lambda verifies that the keyword contains only English letters.
2. A punctuation mark or space triggers `continue` **before** advancing the key. When `++index` reaches the keyword's size, reset it to zero. Encryption and decryption consume the key in exactly the same pattern.
3. With `encrypt == false`, `26 - shift` undoes the same offset after wrapping. For a zero shift, `26` is equivalent to `0` modulo 26.

**Try:** `ATTACK AT DAWN!` with `LEMON` → `LXFOPV EF RNHR!`. The first `A` shifts by `L = 11` to `L`. **Viva:** Why not advance the key on spaces? The program defines the keyword as applying to letters only; both directions must follow that rule.

## Lab 03 — Playfair Cipher

[Source: prepare letter pairs and transform them using a 5×5 key grid](03_Playfair_Cipher_Encrypt_and_Decrypt_Letter_Pairs_with_a_5x5_Key_Grid.cpp)

1. `normalize` keeps English letters, uppercases them, and folds `J` into `I` so 25 symbols fit the grid. It rewrites the string in place, then calls `resize` to remove unused tail characters.
2. The `Playfair` constructor inserts key letters in order, skipping duplicates, then fills unused grid cells with the alphabet except `J`. The `insert` lambda updates both `square` (position → letter) and `position` (letter → position); `-1` means not inserted. A flat cell index gives row `index / 5`, column `index % 5`.
3. `prepare` consumes two different letters at a time. If the next letter repeats the first, insert a filler **without consuming the second copy**. Add a filler at the end if one letter remains. Use `X`, except use `Q` after `X`.
4. For a pair in the **same row**, shift columns right; in the **same column**, shift rows down. In a **rectangle**, keep rows and swap columns (`std::swap`). Index wrapping is modulo 5. Decryption uses step `4`, equivalent to moving one cell left/up modulo 5; the rectangle swap undoes itself.

**Try:** key `MONARCHY`, text `HELLO` → pairs `HE LX LO` → `CFSUPM`. **Viva:** Why does decryption give `HELXLO`? The program decrypts the prepared pairs; it cannot tell which `X` was original or restore punctuation, case, or `J` after normalization.

## Lab 04 — Cyclic Redundancy Check (CRC)

[Source: generate the codeword and check the received bits](04_Cyclic_Redundancy_Check_Generate_a_Codeword_and_Detect_Transmission_Errors.cpp)

1. Bits are strings so leading zeros survive. `find_first_not_of("01")` rejects nonbinary characters. The generator has at least two digits and begins and ends in `1` in this lab. For a generator of length `m`, the remainder has `m - 1` bits.
2. The sender appends `m - 1` zeros, then runs `mod2_divide`. Whenever the current leading bit is `1`, XOR the generator with that window: equal bits become `0`, unequal bits `1`. This is binary polynomial division, so there are no carries or borrows. The remainder is the final `m - 1` bits; append it to the **original data** to form the codeword.
3. The receiver divides the submitted codeword directly, without appending zeros. A remainder containing no `1` means **no error detected**, not proof that no error occurred. The `do … while` lets you check another codeword with `y`/`Y`; EOF or another response ends the loop.

**Try:** data `1101011011`, generator `10011` → remainder `1110`, codeword `11010110111110`. Enter that codeword in the receiver, then try `11010110111111` to see the check reject the changed last bit. **Viva:** CRC detects transmission errors; it does not correct them, encrypt the data, or authenticate the sender.

## Lab 05 — TCP: one server greeting to one client

- **Server:** [05.1_TCP_Server_Send_a_Message_to_One_Client_on_the_Same_Computer.cpp](05.1_TCP_Server_Send_a_Message_to_One_Client_on_the_Same_Computer.cpp) listens on `127.0.0.1:8080` and sends one fixed greeting.
- **Client:** [05.2_TCP_Client_Connect_and_Display_the_Message_from_the_Server.cpp](05.2_TCP_Client_Connect_and_Display_the_Message_from_the_Server.cpp) connects there and prints the greeting. Run the server first, then the client in another terminal; type nothing into either program.

1. Both call `socket(AF_INET, SOCK_STREAM, 0)` for IPv4 TCP. `htonl(INADDR_LOOPBACK)` selects the local machine and `htons(8080)` encodes the port in network byte order. The server sets `SO_REUSEADDR` to `1` at `SOL_SOCKET` before `bind`, then calls `listen(fd, 1)`.
2. The client's `connect` initiates the connection; `accept(fd, nullptr, nullptr)` gives the server a separate connected descriptor without asking for the client's address. `send_message` loops over a `std::string_view`: `send` can write only part of the stream, so `remove_prefix(sent)` leaves the unsent bytes. `MSG_NOSIGNAL` suppresses `SIGPIPE`; `EINTR` retries the interrupted call.
3. The server closes the connected socket, then its listener. The client repeatedly calls `recv` into `char buffer[1024]` and prints exactly the bytes read with `std::cout.write`; `recv == 0` means TCP EOF. It adds a newline and closes.

**Trace:** Connect → `Hello Client! This message is sent from the Server.` → EOF.

**Viva:** Why not read just once? TCP delivers a byte stream, not one receive per send.

## Lab 06 — TCP: numbered greetings to three clients

- **Server:** [06.1_TCP_Server_Accept_Three_Clients_and_Send_Each_a_Numbered_Greeting.cpp](06.1_TCP_Server_Accept_Three_Clients_and_Send_Each_a_Numbered_Greeting.cpp) serves three connections on `127.0.0.1:8081`.
- **Client:** [06.2_TCP_Client_Receive_Its_Greeting_from_the_Three_Client_Server.cpp](06.2_TCP_Client_Receive_Its_Greeting_from_the_Three_Client_Server.cpp) receives one greeting per run. Start the server once, then run the same client three times; no input is needed.

1. The server sets `SO_REUSEADDR` to `1`, binds its IPv4 `SOCK_STREAM` socket to loopback, and calls `listen(fd, clients)` with `clients = 3`. That argument is a pending-connection backlog, not a lifetime client limit. The explicit `for` loop from `index = 1` through `3` sets the lifetime limit.
2. Each iteration calls `accept`, uses `std::to_string(index)` to build a predetermined greeting, sends it using the same `std::string_view`/`remove_prefix` loop with `MSG_NOSIGNAL` as Lab 05, and closes that connection before accepting the next. It closes the listener after the third connection. There are no worker threads or client-supplied IDs.
3. Each client calls `connect`, then loops over `recv` with a 1024-byte buffer, retrying on `EINTR` and printing each positive byte count with `std::cout.write` until TCP EOF.

**Trace:** Second accepted connection → `Hello Client 2! This message is sent from the Server.` → EOF for that client; the main listener still awaits the third.

**Viva:** Does running the same client again preserve its number? No, the number comes from server accept order.

## Lab 07 — UDP: echo typed text to its sender

- **Server:** [07.1_UDP_Server_Echo_Each_Message_Back_to_the_Client_That_Sent_It.cpp](07.1_UDP_Server_Echo_Each_Message_Back_to_the_Client_That_Sent_It.cpp) binds to `127.0.0.1:9090`.
- **Client:** [07.2_UDP_Client_Send_a_Text_Message_and_Print_the_Echoed_Reply.cpp](07.2_UDP_Client_Send_a_Text_Message_and_Print_the_Echoed_Reply.cpp) sends text there. Start the server first, then the client. Type a line and press Enter; `exit` or terminal EOF quits locally without sending. Stop the server separately.

1. Both use `socket(AF_INET, SOCK_DGRAM, 0)` and 65,507-byte buffers (the maximum IPv4 UDP payload). The client's UDP `connect` sets its default peer and filters incoming datagrams by that peer; it does not handshake or make delivery reliable. `std::getline` drops the newline; `send` sends the line bytes as one datagram, without a terminating NUL.
2. The server loops on `recvfrom`, which supplies the byte count and fills `peer` (sender IP **and** port); `socklen_t peer_size` starts at `sizeof(peer)` and receives the address length. `sendto` uses that endpoint and echoes exactly `received` bytes. There is no `listen` or `accept`.
3. The client prints the `recv` bytes with `std::cout.write`. `SO_RCVTIMEO` with `timeval{2, 0}` sets a two-second receive timeout; `EAGAIN`/`EWOULDBLOCK` prints a timeout and exits. Interrupted I/O (`EINTR`) is retried.

**Trace:** Type `hi` → two payload bytes → `Echo from server: hi`.

**Viva:** What does `recv == 0` mean here? An empty datagram (try pressing Enter on a blank line), not TCP EOF.

## Lab 08 — UDP: validate binary text and count ones

- **Server:** [08.1_UDP_Server_Validate_a_Binary_Message_and_Reply_with_the_Number_of_Ones.cpp](08.1_UDP_Server_Validate_a_Binary_Message_and_Reply_with_the_Number_of_Ones.cpp) binds to `127.0.0.1:9091`.
- **Client:** [08.2_UDP_Client_Send_a_Binary_Message_and_Print_the_Number_of_Ones.cpp](08.2_UDP_Client_Send_a_Binary_Message_and_Print_the_Number_of_Ones.cpp) prints each reply. Start the server first, then the client; type `10110`, an invalid example like `10x`, or `exit` to quit locally. Terminal EOF also quits the client; stop the server separately.

1. Both use IPv4 `SOCK_DGRAM`. The client sets its peer with UDP `connect`, reads with `std::getline`, and sends one line as a datagram using `send(message.data(), message.size(), ...)`. It sends characters `'0'` and `'1'`, not packed bits or numeric byte values 0 and 1. The client does not validate.
2. `recvfrom` reads into the server's 65,507-byte buffer and records the sender endpoint. `ones` starts at `0`; `valid = received != 0` rejects empty datagrams. The loop increments for `'1'`, accepts `'0'` without incrementing, and marks invalid and breaks for anything else, including spaces. The `?:` operator selects `Number of ones = ` plus `std::to_string(ones)`, or `Invalid binary message`. `sendto` replies to the recorded endpoint.
3. The client receives into a 64-byte buffer and prints `Server reply: ` plus exactly the bytes read. As in Lab 07, the receive timeout is two seconds (`SO_RCVTIMEO`, `timeval{2, 0}`), and interrupted I/O is retried.

**Trace:** `10110` → `Number of ones = 3`; `10x` → `Invalid binary message`.

**Viva:** Why is `000` valid but a blank line invalid? `000` contains allowed characters and counts zero ones; blank contains no characters.

## Lab 09 — Send a text file and save a server copy

- [09.1_TCP_Server_Receive_a_Text_File_Display_Its_Contents_and_Save_a_Copy.cpp](09.1_TCP_Server_Receive_a_Text_File_Display_Its_Contents_and_Save_a_Copy.cpp) — TCP server on `127.0.0.1:8082`; accepts one client, closes the listener, and writes `server_copy.txt` in its working directory, replacing any previous copy.
- [09.2_TCP_Client_Read_a_Local_Text_File_and_Send_Its_Contents_to_the_Server.cpp](09.2_TCP_Client_Read_a_Local_Text_File_and_Send_Its_Contents_to_the_Server.cpp) — TCP client; start the server first, then run the client and enter `1000_salar_are_less_then_1_murtaza.txt` (or its path).

1. The client opens a binary `ifstream`, reads into an 8192-byte buffer, and uses `gcount()` to get the actual number of bytes read. `sendAll` advances its pointer and reduces the remaining count after each successful `send`.
2. TCP delivers a stream: one `recv` need not match one `send`. The server passes each positive count to both the binary `ofstream.write` and `cout.write`; neither needs a terminating `\0` or newline. The client sends no filename or length header.
3. On success the client closes its socket, so the server sees EOF (`recv == 0`) after the queued data. There is no acknowledgment. `bad()` or `fail() && !eof()` detects a file read error rather than a normal short final chunk. On such an error, `SO_LINGER` set to `linger{1, 0}` enables linger with zero wait, requesting a TCP reset instead of a normal close.

**Trace:** `its true` → 8 payload bytes → the same 8 bytes in `server_copy.txt`, with no newline. The server prints a separate newline before its status message.

**Viva:** Is the buffer size the transfer size? No: sum the positive counts; EOF ends the transfer.

## Lab 10 — Register client IDs, log sessions, and reply to the sender

- [10.1_TCP_Server_Track_Unique_Client_IDs_Log_Join_and_Leave_Times_and_Reply_to_Sender.cpp](10.1_TCP_Server_Track_Unique_Client_IDs_Log_Join_and_Leave_Times_and_Reply_to_Sender.cpp) — TCP server on `127.0.0.1:8083`; runs a detached `std::thread` for each accepted connection (link with `-pthread`).
- [10.2_TCP_Client_Register_a_Unique_ID_Send_Requests_and_Read_Its_Own_Replies.cpp](10.2_TCP_Client_Register_a_Unique_ID_Send_Requests_and_Read_Its_Own_Replies.cpp) — TCP client; start the server, then run one or more clients. Enter a nonempty ID, type requests, and type `exit` to end a session.

1. `send_line` appends `\n` and loops over partial sends. `read_line` consumes bytes until `\n`, not until the next TCP read boundary. The server strips `\r` and rejects an unfinished line once 4096 non-CR bytes accumulate.
2. A shared `vector<Session>` stores `id`, `joined`, and `left`. `lock_guard<mutex>` makes the active-ID check and insertion one operation; an empty `left` means active. Otherwise two workers could both check before either inserts. A duplicate active ID receives `ERROR:` and is disconnected; the client checks the prefix with `rfind(..., 0)`.
3. `time`, `localtime_r`, and `strftime` produce server-local timestamps (`YYYY-MM-DD HH:MM:SS`). The server logs `[JOIN]`, sends `WELCOME`, and replies on that worker's own socket. On `exit`, read failure/EOF, or send failure, it records `left` under the mutex and logs `[LEAVE]`; completed records remain in memory.

**Trace:** ID `ana`, request `hi` → `Server -> ana: 'hi' received (2 bytes)`; `exit` has no reply.

**Viva:** Can `ana` reconnect under the same ID? Yes, once the previous session has a leave timestamp.

## Lab 11 — Upload files concurrently under unique names

- [11.1_TCP_Server_Receive_Files_from_Multiple_Clients_and_Save_Each_with_a_Unique_Name.cpp](11.1_TCP_Server_Receive_Files_from_Multiple_Clients_and_Save_Each_with_a_Unique_Name.cpp) — TCP server on `127.0.0.1:8084`; starts a detached worker per connection (link with `-pthread`).
- [11.2_TCP_Client_Upload_a_Local_File_and_Print_Its_Unique_Stored_Name.cpp](11.2_TCP_Client_Upload_a_Local_File_and_Print_Its_Unique_Stored_Name.cpp) — TCP uploader; start the server first, then enter `1000_salar_are_less_then_1_murtaza.txt` (or its path) at each client prompt.

1. The client sends the basename plus `\n`, then raw binary file bytes counted by `gcount()`. The server accumulates up to 4096 filename bytes before the newline. One `recv` can contain both the header and its first payload bytes; `string_view::substr` retains those bytes without copying. The server strips directory components separated by `/` or `\`, rejects empty, dot, dot-dot, and control-character names, then caps the basename at 228 bytes.
2. `mkdir` creates `received_files` if needed. The mode `0700` grants the owner read/write/search; `0600` grants only owner read/write on the uploaded file. The directory is opened read-only (`O_RDONLY`), must be a directory (`O_DIRECTORY`), and must not be a symlink (`O_NOFOLLOW`). Atomic `fetch_add(1, memory_order_relaxed)` gives each worker a distinct number without coordinating other shared state. `openat` creates `clientN_<basename>` relative to the open directory: `O_WRONLY` opens for writing, and `O_CREAT | O_EXCL` creates only if absent. `EEXIST` means retry with a different number. Writes loop over partial byte counts; `unlinkat` removes an incomplete file from that directory.
3. `shutdown(sock, SHUT_WR)` half-closes the upload: the server sees EOF after the payload, but the client can still receive. After closing the file, the server returns a newline-terminated stored path; the client reads up to 512 acknowledgment bytes and checks the success prefix.

**Trace:** First upload to an empty directory → `received_files/client1_1000_salar_are_less_then_1_murtaza.txt`, containing `its true` (8 bytes, no newline).

**Viva:** Does the header's newline end the upload? No. It ends the filename; EOF ends the payload.

## Lab 12 — List active clients and message one selected ID

- [12.1_TCP_Server_List_Active_Clients_and_Send_a_Message_to_One_Selected_Client_ID.cpp](12.1_TCP_Server_List_Active_Clients_and_Send_a_Message_to_One_Selected_Client_ID.cpp) — TCP server on `127.0.0.1:8085`; run first and type commands in its terminal.
- [12.2_TCP_Client_Stay_Connected_and_Display_Messages_Addressed_to_Its_ID.cpp](12.2_TCP_Client_Stay_Connected_and_Display_Messages_Addressed_to_Its_ID.cpp) — TCP display client; start two copies in separate terminals; type nothing in them.

1. A descriptor is an integer handle for an open resource. Each loop builds a `vector<pollfd>` with terminal input (`STDIN_FILENO`), the listening socket, and one connected socket per entry in `map<int, int> clients` (ID → descriptor). `poll(..., -1)` waits indefinitely for activity; `POLLIN` requests read readiness and `revents` records what occurred. No worker threads are involved.
2. The server checks existing sockets first, discards any bytes they send, and closes/erases entries on EOF or `recv` error. A ready listener can accept a new socket; `next_id++` assigns an ID starting at 1, and the socket is registered only if sending its greeting succeeds.
3. Terminal `read` bytes accumulate until newline. `istringstream` parses `list`, `send <client id> <message>`, or `quit`. `list` prints registered IDs; `send` looks up exactly one descriptor and writes `Server says: ...` plus newline to it (an absent ID is reported). `quit` or terminal EOF closes the sockets. The display client prints the exact count returned by each `recv` and flushes; it does not parse IDs or wait for whole lines.

**Trace:** After clients 1 and 2 connect, `list` shows both; `send 2 hello there` prints `Server says: hello there` only in client 2.

**Viva:** Is `2` a socket descriptor sent in each message? No. It is a server-assigned key; the server picks the socket before sending.
