/* Loopback stand-in for the §4A proposer: /health plus /v1/chat/completions.
 * Test-only server for compute/20261217-39 addendum 3.  The first chat
 * completion request answers HTTP 500; later requests answer a valid
 * manager_proposal/v1 JSON string with a MAX_ITER old/new pair read from the
 * posted prompt.  Every chat-completion POST is logged with its HTTP status.
 * Usage: loopback_proposer -m MODEL --host 127.0.0.1 --port PORT --log FILE
 */
#include <arpa/inet.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <unistd.h>

static int find_sub(const char *hay, size_t n, const char *needle) {
    size_t m = strlen(needle);
    if (m > n) return -1;
    for (size_t i = 0; i + m <= n; i++) {
        if (memcmp(hay + i, needle, m) == 0) return (int)i;
    }
    return -1;
}

static int parse_json_string(const char *body, size_t n, const char *key, char *out, size_t cap) {
    char pat[128];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    int at = find_sub(body, n, pat);
    if (at < 0) return 0;
    size_t p = (size_t)at + strlen(pat);
    while (p < n && (body[p] == ' ' || body[p] == ':')) p++;
    if (p >= n || body[p] != '"') return 0;
    p++;
    size_t o = 0;
    while (p < n && body[p] != '"' && o + 1 < cap) {
        if (body[p] == '\\' && p + 1 < n) { p++; body[p] == 'n' ? (out[o++] = '\n') : (out[o++] = body[p]); p++; }
        else out[o++] = body[p++];
    }
    out[o] = 0;
    return 1;
}

static int parse_content_length(const char *req, size_t n) {
    const char *p = req;
    while ((size_t)(p - req) < n) {
        const char *e = strstr(p, "\r\n");
        if (!e) break;
        if (strncasecmp(p, "Content-Length:", 15) == 0) return atoi(p + 15);
        p = e + 2;
    }
    return 0;
}

static int read_http(int c, char *buf, size_t cap, size_t *body_off, size_t *body_len) {
    size_t used = 0;
    char *hdr_end = NULL;
    while (used + 1 < cap) {
        ssize_t r = read(c, buf + used, cap - used - 1);
        if (r <= 0) break;
        used += (size_t)r;
        buf[used] = 0;
        hdr_end = strstr(buf, "\r\n\r\n");
        if (hdr_end) break;
    }
    if (!hdr_end) return 0;
    *body_off = (size_t)(hdr_end + 4 - buf);
    int cl = parse_content_length(buf, *body_off);
    size_t want = *body_off + (size_t)(cl > 0 ? cl : 0);
    while (used < want && used + 1 < cap) {
        ssize_t r = read(c, buf + used, cap - used - 1);
        if (r <= 0) break;
        used += (size_t)r;
    }
    buf[used] = 0;
    *body_len = used > *body_off ? used - *body_off : 0;
    return 1;
}

static void send_all(int c, const char *data, size_t len) {
    size_t off = 0;
    while (off < len) {
        ssize_t w = write(c, data + off, len - off);
        if (w <= 0) break;
        off += (size_t)w;
    }
}

static void send_json(int c, int status, const char *reason, const char *body) {
    char hdr[512];
    int hl = snprintf(hdr, sizeof(hdr),
        "HTTP/1.1 %d %s\r\nContent-Type: application/json\r\nContent-Length: %zu\r\nConnection: close\r\n\r\n",
        status, reason, strlen(body));
    send_all(c, hdr, (size_t)hl);
    send_all(c, body, strlen(body));
}

int main(int argc, char **argv) {
    int port = 0;
    const char *log_path = NULL;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--port") == 0 && i + 1 < argc) port = atoi(argv[++i]);
        else if (strcmp(argv[i], "--log") == 0 && i + 1 < argc) log_path = argv[++i];
    }
    if (port <= 0 || port > 65535 || !log_path) {
        fprintf(stderr, "loopback_proposer: --port and --log are required\n");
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
    static char body[262144];
    static char seen[2048][64];
    int seen_n = 0;
    int chat_count = 0;
    int post_count = 0;
    for (;;) {
        int c = accept(s, NULL, NULL);
        if (c < 0) continue;
        size_t body_off = 0, body_len = 0;
        if (!read_http(c, body, sizeof(body), &body_off, &body_len)) { close(c); continue; }
        const char *req = body;
        const char *payload = body + body_off;
        if (strncmp(req, "GET /health ", 12) == 0) {
            send_json(c, 200, "OK", "{\"status\":\"ok\"}");
        } else if (strncmp(req, "POST /v1/chat/completions ", 26) == 0) {
            post_count++;
            chat_count++;
            int status = 500;
            if (chat_count == 1) {
                send_json(c, 500, "Internal Server Error",
                          "{\"error\":{\"message\":\"loopback stand-in HTTP 500\",\"type\":\"server_error\",\"param\":null,\"code\":null}}");
            } else {
                char prompt[20000];
                const char *cand = payload;
                parse_json_string(payload, body_len, "content", prompt, sizeof(prompt));
                if (strstr(prompt, "MAX_ITER = ")) cand = prompt;
                const char *p = strstr(cand, "MAX_ITER = ");
                char oldv[64] = "40";
                char newv[64] = "41";
                if (p) {
                    p += strlen("MAX_ITER = ");
                    size_t k = 0;
                    while (*p && k + 1 < sizeof(oldv) &&
                           ((*p >= '0' && *p <= '9') || *p == '.' || *p == '-' || *p == '+' || *p == 'e' || *p == 'E')) {
                        oldv[k++] = *p++;
                    }
                    oldv[k] = 0;
                    int trial_index = 0;
                    const char *tp = strstr(cand, "Budget index (trial number): ");
                    if (tp) {
                        tp += strlen("Budget index (trial number): ");
                        trial_index = atoi(tp);
                    }
                    if (trial_index > 0) {
                        /* Deterministic from the prompt alone, so both arms see the same proposal. */
                        snprintf(newv, sizeof(newv), "%d", 100000 + trial_index);
                    } else if (k > 0 && strchr(oldv, '.') == NULL) {
                        long v = strtol(oldv, NULL, 10);
                        for (int step = 1; step < 10000; step++) {
                            snprintf(newv, sizeof(newv), "%ld", v + step);
                            int dup = 0;
                            for (int j = 0; j < seen_n; j++) {
                                if (strcmp(seen[j], newv) == 0) { dup = 1; break; }
                            }
                            if (!dup) break;
                        }
                    } else if (k > 0) {
                        double v = strtod(oldv, NULL);
                        for (int step = 1; step < 10000; step++) {
                            snprintf(newv, sizeof(newv), "%.10g", v + 0.0001 * step);
                            int dup = 0;
                            for (int j = 0; j < seen_n; j++) {
                                if (strcmp(seen[j], newv) == 0) { dup = 1; break; }
                            }
                            if (!dup) break;
                        }
                    }
                    if (seen_n < 2048) {
                        strncpy(seen[seen_n], newv, 63);
                        seen[seen_n][63] = 0;
                        seen_n++;
                    }
                }
                char content[512];
                snprintf(content, sizeof(content),
                    "{\\\"rationale\\\":\\\"loopback valid proposal\\\",\\\"summary\\\":\\\"raise MAX_ITER\\\","
                    "\\\"objective\\\":\\\"change MAX_ITER from %s to %s\\\","
                    "\\\"param\\\":\\\"MAX_ITER\\\",\\\"old_value\\\":\\\"%s\\\",\\\"new_value\\\":\\\"%s\\\"}",
                    oldv, newv, oldv, newv);
                char resp[4096];
                snprintf(resp, sizeof(resp),
                    "{\"id\":\"chatcmpl-loopback-%d\",\"object\":\"chat.completion\",\"created\":1700000000,"
                    "\"model\":\"gemma4_31b\",\"choices\":[{\"index\":0,\"message\":{\"role\":\"assistant\","
                    "\"content\":\"%s\"},\"finish_reason\":\"stop\"}],"
                    "\"usage\":{\"prompt_tokens\":8,\"completion_tokens\":8,\"total_tokens\":16}}",
                    chat_count, content);
                send_json(c, 200, "OK", resp);
                status = 200;
            }
            FILE *lf = fopen(log_path, "a");
            if (lf) {
                fprintf(lf, "{\"seq\":%d,\"method\":\"POST\",\"path\":\"/v1/chat/completions\",\"status\":%d}\n",
                        post_count, status);
                fflush(lf);
                fclose(lf);
            }
        } else {
            send_json(c, 404, "Not Found", "{\"status\":\"not_found\"}");
        }
        close(c);
    }
    return 0;
}
