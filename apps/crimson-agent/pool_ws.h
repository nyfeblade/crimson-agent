// Framing for one CDP connection. The child uses crimson.net to compute the
// standard handshake key. One child response can contain multiple CDP events.
static int ws_send(int fd, int opcode, const void *data, size_t n) {
    uint8_t h[10] = { (uint8_t)(128 | opcode), (uint8_t)n };
    size_t len = 2;
    if (n >= 126) {
        len = n <= 65535 ? 4 : 10;
        h[1] = len == 4 ? 126 : 127;
        for (size_t i = 2; i < len; i++) h[i] = (uint8_t)((uint64_t)n >> (8 * (len-i-1)));
    }
    int64_t until = now_ms() + IO_MS;
    return send_all(fd, h, len, -1, until) && send_all(fd, data, n, -1, until);
}

static int ws_message(int fd, Worker *w) {
    int64_t until = now_ms() + IDLE_MS;
    uint8_t *msg = NULL;
    size_t used = 0;
    char *batch = NULL;
    int ok = 0;
    for (;;) {
        uint8_t h[2], mask[4], ext[8];
        if (!read_all(fd, h, 2, until) || !(h[1]&128) || (h[0]&112)) goto done;
        int op = h[0]&15, fin = h[0]&128;
        uint64_t n = h[1]&127;
        if (n >= 126) {
            size_t size = n == 126 ? 2 : 8;
            if (!read_all(fd, ext, size, until)) goto done;
            n = 0;
            for (size_t i=0; i<size; i++) n = n*256 + ext[i];
            if (n < 126 || (size == 8 && n <= 65535)) goto done;
        }
        if (n > REQUEST_LIMIT - used || !read_all(fd, mask, 4, until)) goto done;
        if (op >= 8) {
            uint8_t buf[125];
            if (!fin || n > sizeof buf || !read_all(fd, buf, n, until)) goto done;
            for (size_t i=0; i<n; i++) buf[i] ^= mask[i%4];
            if (op == 8) { ws_send(fd, 8, buf, n); goto done; }
            if (op == 9 && !ws_send(fd, 10, buf, n)) goto done;
            if (op != 9 && op != 10) goto done;
            continue;
        }
        if (op != (msg ? 0 : 1)) goto done;
        uint8_t *next = realloc(msg, used + n + 1);
        if (!next) goto done;
        msg = next;
        if (!read_all(fd, msg + used, n, until)) goto done;
        for (size_t i=0; i<n; i++) msg[used+i] ^= mask[i%4];
        used += n;
        if (fin) break;
    }
    if (!json_line((char *)msg, used)) goto done;
    batch = exchange_line(w, fd, (char *)msg, now_ms()+pool.timeout);
    if (!batch) goto done;
    char *p = batch;
    while (*p) {
        char *sep = strchr(p, 30);
        if (sep) *sep = 0;
        if (!ws_send(fd, 1, p, strlen(p))) goto done;
        if (!sep) break;
        p = sep+1;
    }
    ok = 1;
done:
    free(batch);
    free(msg);
    return ok;
}

static int websocket(int fd, const char *key) {
    const char *alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/";
    if (!key || strlen(key) != 24 || strspn(key, alphabet) != 22 || strcmp(key+22, "==")) return 400;
    int err;
    int64_t until = now_ms() + pool.timeout;
    Worker *w = acquire(CDP, "", until, &err);
    if (!w) return err;
    char hello[48], head[240];
    snprintf(hello, sizeof hello, "{\"key\":\"%s\"}", key);
    char *token = exchange_line(w, fd, hello, until);
    int status = 502;
    if (token && strlen(token) == 28 && strspn(token, alphabet) == 27 && token[27] == '=') {
        snprintf(head, sizeof head, "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
            "Connection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n", token);
        status = 0;
        if (send_all(fd, head, strlen(head), -1, until)) while (ws_message(fd, w)) {}
    }
    free(token);
    release(w, 1, NULL);
    return status;
}
