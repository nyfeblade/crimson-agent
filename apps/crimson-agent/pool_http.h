static void http_reply(int fd, int status, const char *json) {
    char head[320];
    const char *reason = status == 200 ? "OK" : status == 404 ? "Not Found" :
        status == 503 ? "Service Unavailable" : status == 504 ? "Gateway Timeout" :
        status == 502 ? "Bad Gateway" : "Request Error";
    snprintf(head, sizeof head, "HTTP/1.1 %d %s\r\nContent-Type: application/json; charset=utf-8\r\n"
        "Connection: close\r\nX-Content-Type-Options: nosniff\r\nCache-Control: no-store\r\n"
        "Content-Length: %zu\r\n\r\n", status, reason, strlen(json));
    int64_t until = now_ms() + IO_MS;
    if (send_all(fd, head, strlen(head), -1, until)) send_all(fd, json, strlen(json), -1, until);
}

static int dispatch(int fd, const char *method, const char *path, char *input) {
    int browse = !strcmp(path, "/browse");
    int create = !strcmp(path, "/session") && !strcmp(method, "POST");
    char sid[33] = "";
    if (browse) {
        if (strcmp(method, "POST")) return 405;
    } else if (!create) {
        if (strncmp(path, "/session/", 9) || strspn(path+9, "0123456789abcdef") != 32 ||
            (path[41] && path[41] != '/')) return 404;
        memcpy(sid, path+9, 32);
    }
    int err;
    int64_t until = now_ms() + pool.timeout;
    Worker *w = acquire(browse ? BROWSE : DRIVER, sid, until, &err);
    if (!w) {
        if (err != 404) return err;
        http_reply(fd, 404, "{\"value\":{\"error\":\"invalid session id\",\"message\":\"Unknown session\",\"stacktrace\":\"\"}}");
        return 0;
    }
    char *output;
    if (browse) {
        output = exchange_line(w, fd, input, until);
    } else {
        if (create) {
            unsigned char bytes[16];
            if (getentropy(bytes, sizeof bytes)) { release(w, 1, NULL); return 500; }
            for (int i=0; i<16; i++) snprintf(sid + i*2, 3, "%02x", bytes[i]);
        }
        size_t cap = strlen(input) + strlen(path) + 128;
        char *req = malloc(cap);
        if (!req) { release(w, 1, NULL); return 500; }
        snprintf(req, cap, "{\"method\":\"%s\",\"path\":\"%s\",\"sid\":\"%s\",\"body\":%s}",
                 method, path, sid, input);
        output = exchange_line(w, fd, req, until);
        free(req);
    }
    if (!output) {
        int status = errno == ETIMEDOUT ? 504 : 502;
        release(w, 1, NULL);
        return status;
    }
    int status = 200, end = 0;
    const char *body = output;
    if (!browse) {
        if (strspn(output, "0123456789") != 3 || output[3] != ' ' ||
            (status = atoi(output)) < 200 || status > 599) {
            free(output);
            release(w, 1, NULL);
            return 502;
        }
        body += 4;
        end = (create && status != 200) || (!strcmp(method,"DELETE") && strlen(path) == 41);
    }
    release(w, end, !browse && !end ? sid : NULL);
    http_reply(fd, status, body);
    free(output);
    return 0;
}

static int handle(int fd) {
    int64_t until = now_ms() + IO_MS;
    char head[HEAD_LIMIT+1], *end = NULL;
    size_t used = 0;
    while (used < HEAD_LIMIT) {
        ssize_t n = receive(fd, head+used, HEAD_LIMIT-used, -1, until);
        if (n <= 0) return 0;
        used += (size_t)n;
        head[used] = 0;
        if ((end = strstr(head, "\r\n\r\n"))) break;
    }
    if (!end) return 400;
    size_t available = used - (size_t)(end+4-head);
    *end = 0;
    char *method = head, *path = strchr(head, ' ');
    if (!path) return 400;
    *path++ = 0;
    char *version = strchr(path, ' ');
    if (!version) return 400;
    *version++ = 0;
    if (strncmp(version, "HTTP/1.1\r\n", 10) || strlen(path) > 2048 ||
        path[strspn(path,"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._~/%")] ||
        (strcmp(method,"GET") && strcmp(method,"POST") && strcmp(method,"DELETE"))) return 400;
    int host = 0, upgrade = 0, ws13 = 0, json = 0;
    char *key = NULL;
    long len = -1;
    for (char *p = version + 10; p && *p; ) {
        char *next = strstr(p, "\r\n");
        if (next) { *next = 0; next += 2; }
        char *val = strchr(p, ':');
        if (!val || val == p) return 400;
        *val++ = 0;
        for (char *c = p; *c; c++) if (!isalnum((unsigned char)*c) && *c != '-' && *c != '_') return 400;
        while (*val == ' ' || *val == '\t') val++;
        if (strpbrk(val, "\r\n")) return 400;
        if (!strcasecmp(p, "Host")) {
            char a[48], b[48];
            snprintf(a, sizeof a, "127.0.0.1:%d", pool.port);
            snprintf(b, sizeof b, "localhost:%d", pool.port);
            if (host || (strcmp(val,a) && strcasecmp(val,b))) return 403;
            host = 1;
        } else if (!strcasecmp(p,"Origin") || !strcasecmp(p,"Sec-Fetch-Site")) return 403;
        else if (!strcasecmp(p,"Transfer-Encoding") || !strcasecmp(p,"Expect")) return 400;
        else if (!strcasecmp(p,"Content-Length")) {
            if (len != -1 || !*val || val[strspn(val,"0123456789")]) return 400;
            len = strtol(val, NULL, 10);
            if (len > REQUEST_LIMIT) return 413;
        } else if (!strcasecmp(p,"Content-Type")) {
            if (json || strncasecmp(val,"application/json",16) || (val[16] && val[16]!=';')) return 415;
            json = 1;
        } else if (!strcasecmp(p,"Upgrade")) upgrade = !strcasecmp(val,"websocket");
        else if (!strcasecmp(p,"Sec-WebSocket-Key")) key = val;
        else if (!strcasecmp(p,"Sec-WebSocket-Version")) ws13 = !strcmp(val,"13");
        p = next;
    }
    if (!host) return 400;
    if (!strcmp(method,"GET")) {
        if (available || len > 0) return 400;
        char out[512];
        if (!strcmp(path,"/health") || !strcmp(path,"/status")) {
            int busy = 0;
            pthread_mutex_lock(&lock);
            for (int i=0; i<pool.n; i++) busy += pool.slot[i].busy || pool.slot[i].sid[0];
            unsigned replaced = pool.replacements;
            pthread_mutex_unlock(&lock);
            if (!strcmp(path,"/status")) snprintf(out,sizeof out,
                "{\"value\":{\"ready\":%s,\"message\":\"Crimson\"}}", busy < pool.n ? "true" : "false");
            else snprintf(out,sizeof out,"{\"ok\":true,\"workers\":%d,\"busy\":%d,\"replacements\":%u}",
                pool.n,busy,replaced);
            http_reply(fd,200,out);
            return 0;
        }
        if (!strcmp(path,"/json/version") || !strcmp(path,"/json/version/")) {
            snprintf(out,sizeof out,"{\"Browser\":\"Crimson/0.4.6-dev\",\"User-Agent\":\"Crimson-Agent/0.4.6-dev\",\"Protocol-Version\":\"1.3\","
                "\"webSocketDebuggerUrl\":\"ws://127.0.0.1:%d/devtools/browser/crimson\"}",pool.port);
            http_reply(fd,200,out);
            return 0;
        }
        if (!strcmp(path,"/devtools/browser/crimson")) return upgrade && ws13 ? websocket(fd,key) : 400;
    }
    if (len < 0) len = 0;
    if (available > (size_t)len || (!strcmp(method,"POST") && !len)) return 400;
    if (len && !json) return 415;
    char *body = malloc((size_t)len + 3);
    if (!body) return 500;
    int status = 400;
    memcpy(body, end+4, available);
    if (!len) { strcpy(body, "{}"); status = dispatch(fd,method,path,body); }
    else if (read_all(fd,(uint8_t *)body+available,(size_t)len-available,until) && json_line(body,(size_t)len))
        status = dispatch(fd,method,path,body);
    free(body);
    return status;
}
