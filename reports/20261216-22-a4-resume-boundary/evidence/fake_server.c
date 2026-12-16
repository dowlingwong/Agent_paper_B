/* Minimal HTTP /health server for the compute/20261216-22 scripted run.
 * Name is pinned as proposer_server_path; /proc/<pid>/exe equals this ELF.
 * argv carries "-m <fake_model>" so the proposer process identity check passes.
 */
#include <arpa/inet.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int port = 0;
    for (int i = 1; i + 1 < argc; i++) {
        if (strcmp(argv[i], "--port") == 0) {
            port = atoi(argv[i + 1]);
        }
    }
    if (port <= 0 || port > 65535) {
        fprintf(stderr, "fake_server: --port is required\n");
        return 64;
    }
    signal(SIGPIPE, SIG_IGN);
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) { perror("socket"); return 1; }
    int one = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in addr;
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = htons((unsigned short)port);
    if (bind(s, (struct sockaddr *)&addr, sizeof(addr)) != 0) { perror("bind"); return 1; }
    if (listen(s, 64) != 0) { perror("listen"); return 1; }
    const char body[] = "{\"status\":\"ok\"}";
    char resp[256];
    int rlen = snprintf(resp, sizeof(resp),
        "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %zu\r\nConnection: close\r\n\r\n%s",
        strlen(body), body);
    for (;;) {
        int c = accept(s, NULL, NULL);
        if (c < 0) continue;
        char buf[4096];
        ssize_t n = read(c, buf, sizeof(buf));
        (void)n;
        ssize_t off = 0;
        while (off < rlen) {
            ssize_t w = write(c, resp + off, (size_t)(rlen - off));
            if (w <= 0) break;
            off += w;
        }
        close(c);
    }
    return 0;
}
