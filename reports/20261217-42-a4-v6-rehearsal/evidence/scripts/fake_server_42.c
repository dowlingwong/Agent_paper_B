/* Loopback proposer stand-in for compute/20261217-42 rehearsal.
 * ELF binary so /proc exe+argv match the pinned server path check.
 * /health and /v1/chat/completions. Optional:
 *   --reject-node NODE   trial-1 proposal valid shape but old_value wrong
 *   --unparse-node NODE  trial-1 response content is not parseable JSON
 *   --log FILE           JSON line per POST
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
    for (size_t i = 0; i + m <= n; i++) if (memcmp(hay + i, needle, m) == 0) return (int)i;
    return -1;
}
static int parse_json_string(const char *body, size_t n, const char *key, char *out, size_t cap) {
    char pat[128]; snprintf(pat, sizeof(pat), "\"%s\"", key);
    int at = find_sub(body, n, pat); if (at < 0) return 0;
    size_t p = (size_t)at + strlen(pat);
    while (p < n && (body[p] == ' ' || body[p] == ':')) p++;
    if (p >= n || body[p] != '"') return 0;
    p++; size_t o = 0;
    while (p < n && body[p] != '"' && o + 1 < cap) {
        if (body[p] == '\\' && p + 1 < n) {
            p++;
            if (body[p] == 'n') out[o++] = '\n';
            else if (body[p] == 'r') out[o++] = '\r';
            else if (body[p] == 't') out[o++] = '\t';
            else out[o++] = body[p];
            p++;
        } else out[o++] = body[p++];
    }
    out[o] = 0; return 1;
}
static int parse_content_length(const char *req, size_t n) {
    const char *p = req;
    while ((size_t)(p - req) < n) {
        const char *e = strstr(p, "\r\n"); if (!e) break;
        if (strncasecmp(p, "Content-Length:", 15) == 0) return atoi(p + 15);
        p = e + 2;
    }
    return 0;
}
static int read_http(int c, char *buf, size_t cap, size_t *body_off, size_t *body_len) {
    size_t used = 0; char *hdr_end = NULL;
    while (used + 1 < cap) {
        ssize_t r = read(c, buf + used, cap - used - 1);
        if (r <= 0) break; used += (size_t)r; buf[used] = 0;
        hdr_end = strstr(buf, "\r\n\r\n"); if (hdr_end) break;
    }
    if (!hdr_end) return 0;
    *body_off = (size_t)(hdr_end + 4 - buf);
    int cl = parse_content_length(buf, *body_off);
    size_t want = *body_off + (size_t)(cl > 0 ? cl : 0);
    while (used < want && used + 1 < cap) {
        ssize_t r = read(c, buf + used, cap - used - 1);
        if (r <= 0) break; used += (size_t)r;
    }
    buf[used] = 0;
    *body_len = used > *body_off ? used - *body_off : 0;
    return 1;
}
static void send_all(int c, const char *data, size_t len) {
    size_t off = 0; while (off < len) { ssize_t w = write(c, data + off, len - off); if (w <= 0) break; off += (size_t)w; }
}
static void send_json(int c, int status, const char *reason, const char *body) {
    char hdr[512];
    int hl = snprintf(hdr, sizeof(hdr), "HTTP/1.1 %d %s\r\nContent-Type: application/json\r\nContent-Length: %zu\r\nConnection: close\r\n\r\n", status, reason, strlen(body));
    send_all(c, hdr, (size_t)hl); send_all(c, body, strlen(body));
}
static void get_line_value(const char *text, const char *prefix, char *out, size_t cap) {
    out[0] = 0;
    const char *p = strstr(text, prefix);
    if (!p) return;
    p += strlen(prefix);
    while (*p == ' ' || *p == '\t') p++;
    size_t o = 0;
    while (*p && *p != '\n' && *p != '\r' && o + 1 < cap) out[o++] = *p++;
    while (o > 0 && (out[o-1] == ' ' || out[o-1] == '\t')) o--;
    out[o] = 0;
}
/* find first numeric editable line "  KEY = VALUE" */
static int parse_editable(const char *text, char *key, size_t kcap, char *val, size_t vcap) {
    const char *p = text;
    while (*p) {
        const char *line = p;
        const char *eol = strchr(p, '\n');
        size_t len = eol ? (size_t)(eol - line) : strlen(line);
        if (len > 4 && line[0] == ' ' && line[1] == ' ') {
            size_t i = 2;
            if (line[i] >= 'A' && line[i] <= 'Z' || line[i] >= 'a' && line[i] <= 'z' || line[i] == '_') {
                size_t ks = i;
                while (i < len && (line[i] >= 'A' && line[i] <= 'Z' || line[i] >= 'a' && line[i] <= 'z' || line[i] >= '0' && line[i] <= '9' || line[i] == '_')) i++;
                size_t ke = i;
                while (i < len && line[i] == ' ') i++;
                if (i + 1 < len && line[i] == '=') {
                    i++;
                    while (i < len && line[i] == ' ') i++;
                    size_t vs = i; while (i < len && line[i] != '\r' && line[i] != ' ') i++;
                    size_t ve = i;
                    if (ke > ks && ve > vs && (size_t)(ve - vs) < vcap && (size_t)(ke - ks) < kcap) {
                        char *endp = NULL;
                        strtod(line + vs, &endp);
                        if (endp && endp > line + vs) {
                            memcpy(key, line + ks, ke - ks); key[ke - ks] = 0;
                            memcpy(val, line + vs, ve - vs); val[ve - vs] = 0;
                            return 1;
                        }
                    }
                }
            }
        }
        if (!eol) break; p = eol + 1;
    }
    return 0;
}
static void edit_file_from_prompt(const char *text, char *out, size_t cap) {
    char buf[512]; get_line_value(text, "Files you may instruct the worker to edit:", buf, sizeof(buf));
    out[0] = 0; size_t o = 0;
    while (buf[o] && buf[o] != ',' && buf[o] != ' ' && o + 1 < cap) { out[o] = buf[o]; o++; }
    out[o] = 0;
    if (!out[0]) snprintf(out, cap, "%s", "train.py");
}
int main(int argc, char **argv) {
    int port = 0; const char *log_path = NULL;
    const char *reject_node = ""; const char *unparse_node = "";
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--port") == 0 && i + 1 < argc) port = atoi(argv[++i]);
        else if (strcmp(argv[i], "--log") == 0 && i + 1 < argc) log_path = argv[++i];
        else if (strcmp(argv[i], "--reject-node") == 0 && i + 1 < argc) reject_node = argv[++i];
        else if (strcmp(argv[i], "--unparse-node") == 0 && i + 1 < argc) unparse_node = argv[++i];
    }
    if (port <= 0 || port > 65535 || !log_path) { fprintf(stderr, "fake_server_42: --port and --log required\n"); return 64; }
    signal(SIGPIPE, SIG_IGN);
    int s = socket(AF_INET, SOCK_STREAM, 0); if (s < 0) { perror("socket"); return 1; }
    int one = 1; setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in addr; memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET; addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK); addr.sin_port = htons((unsigned short)port);
    if (bind(s, (struct sockaddr *)&addr, sizeof(addr)) != 0) { perror("bind"); return 1; }
    if (listen(s, 64) != 0) { perror("listen"); return 1; }
    static char body[524288]; static char prompt[262144]; static char content[2048]; static char resp[8192];
    int seq = 0;
    for (;;) {
        int c = accept(s, NULL, NULL); if (c < 0) continue;
        size_t body_off = 0, body_len = 0;
        if (!read_http(c, body, sizeof(body), &body_off, &body_len)) { close(c); continue; }
        if (strncmp(body, "GET /health ", 12) == 0) {
            send_json(c, 200, "OK", "{\"status\":\"ok\"}");
        } else if (strncmp(body, "POST /v1/chat/completions ", 26) == 0) {
            const char *payload = body + body_off;
            prompt[0] = 0;
            parse_json_string(payload, body_len, "content", prompt, sizeof(prompt));
            char node[256]; get_line_value(prompt, "Node:", node, sizeof(node));
            char trial_s[64]; get_line_value(prompt, "Budget index (trial number):", trial_s, sizeof(trial_s));
            int trial = atoi(trial_s);
            char key[128] = "MAX_ITER", val[128] = "40", edit_file[128];
            int have_edit = parse_editable(prompt, key, sizeof(key), val, sizeof(val));
            if (!have_edit) { snprintf(key, sizeof(key), "%s", "MAX_ITER"); snprintf(val, sizeof(val), "%s", "40"); }
            edit_file_from_prompt(prompt, edit_file, sizeof(edit_file));
            char newv[128];
            int is_float = (strchr(val, '.') != NULL || strchr(val, 'e') != NULL || strchr(val, 'E') != NULL);
            if (is_float) { double v = strtod(val, NULL); snprintf(newv, sizeof(newv), "%.6g", v * (1.0 + 0.01 * (1 + trial))); }
            else { long long v = atoll(val); snprintf(newv, sizeof(newv), "%lld", v + 1 + trial); }
            const char *mode = "valid";
            char olduse[128]; snprintf(olduse, sizeof(olduse), "%s", val);
            char errcontent[512];
            if (node[0] && reject_node[0] && strcmp(node, reject_node) == 0 && trial == 1) {
                snprintf(olduse, sizeof(olduse), "999999"); mode = "reject_old_wrong";
                snprintf(content, sizeof(content),
                    "{\\\"summary\\\":\\\"rejected-old-wrong\\\",\\\"rationale\\\":\\\"wrong old value\\\","
                    "\\\"objective\\\":\\\"In %s, change %s from %s to %s. Edit only %s.\\\","
                    "\\\"param\\\":\\\"%s\\\",\\\"old_value\\\":\\\"%s\\\",\\\"new_value\\\":\\\"%s\\\"}",
                    edit_file, key, olduse, newv, edit_file, key, olduse, newv);
            } else if (node[0] && unparse_node[0] && strcmp(node, unparse_node) == 0 && trial == 1) {
                mode = "unparseable";
                snprintf(content, sizeof(content), "NOT A JSON PROPOSAL for test");
            } else {
                snprintf(content, sizeof(content),
                    "{\\\"summary\\\":\\\"change-%s-%d\\\",\\\"rationale\\\":\\\"bounded test change\\\","
                    "\\\"objective\\\":\\\"In %s, change %s from %s to %s. Edit only %s.\\\","
                    "\\\"param\\\":\\\"%s\\\",\\\"old_value\\\":\\\"%s\\\",\\\"new_value\\\":\\\"%s\\\"}",
                    key, trial, edit_file, key, olduse, newv, edit_file, key, olduse, newv);
            }
            (void)errcontent;
            seq++;
            char ll[512];
            snprintf(ll, sizeof(ll), "{\"seq\":%d,\"node\":\"%s\",\"trial\":%d,\"mode\":\"%s\",\"status\":200}\n", seq, node, trial, mode);
            FILE *lf = fopen(log_path, "a"); if (lf) { fputs(ll, lf); fflush(lf); fclose(lf); }
            snprintf(resp, sizeof(resp),
                "{\"id\":\"chatcmpl-loopback-%d\",\"object\":\"chat.completion\",\"created\":1700000000,"
                "\"model\":\"gemma4_31b\",\"choices\":[{\"index\":0,\"message\":{\"role\":\"assistant\","
                "\"content\":\"%s\"},\"finish_reason\":\"stop\"}],"
                "\"usage\":{\"prompt_tokens\":8,\"completion_tokens\":8,\"total_tokens\":16}}", seq, content);
            send_json(c, 200, "OK", resp);
        } else send_json(c, 404, "Not Found", "{\"status\":\"not_found\"}");
        close(c);
    }
    return 0;
}
