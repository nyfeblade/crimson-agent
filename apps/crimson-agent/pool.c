// Local HTTP supervisor. Only the executable path and startup grant can reach
// posix_spawn. Each lease exclusively owns a private JSON-lines socketpair.
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <arpa/inet.h>
#include <ctype.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <spawn.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <sys/random.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif

extern char **environ;
enum { MAX_WORKERS = 64, REQUEST_LIMIT = 8 << 20, REPLY_LIMIT = 32 << 20,
       HEAD_LIMIT = 16384, IDLE_MS = 120000, IO_MS = 10000 };
typedef enum { BROWSE, DRIVER, CDP } Mode;
typedef struct {
    int fd, busy;
    pid_t pid;
    char sid[33];
    int64_t last;
    Mode mode;
} Worker;
typedef struct {
    int listener, n, port, timeout;
    char exe[PATH_MAX], origin[8193];
    Worker slot[MAX_WORKERS];
    unsigned replacements;
} Server;
static Server pool;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_mutex_t accept_lock = PTHREAD_MUTEX_INITIALIZER;
static _Atomic sig_atomic_t stopping;

static void stop_server(int sig) { (void)sig; stopping = 1; }

static int64_t now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (int64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

static int nonblocking(int fd) {
    int f = fcntl(fd, F_GETFL);
    return f >= 0 && fcntl(fd, F_SETFL, f | O_NONBLOCK) == 0;
}

// All transfer deadlines are absolute, including queue time and partial writes.
// During an exchange also watch for a disconnected caller.
static int ready(int fd, short event, int peer, int64_t until) {
    struct pollfd p[] = {{fd, event, 0}, {peer, POLLIN, 0}};
    while (!stopping) {
        int64_t left = until - now_ms();
        if (left <= 0) { errno = ETIMEDOUT; return 0; }
        int n = poll(p, 2, (int)(left > 100 ? 100 : left));
        if (n < 0 && errno == EINTR) continue;
        if (n < 0) return 0;
        if (p[1].revents) {
            char byte;
            if (recv(peer, &byte, 1, MSG_PEEK) <= 0) { errno = ECONNRESET; return 0; }
            // A queued WS request need not block the current exchange.
            p[1].fd = -1;
        }
        if (p[0].revents & event) return 1;
        if (p[0].revents) { errno = EPIPE; return 0; }
    }
    errno = ECANCELED;
    return 0;
}

static ssize_t receive(int fd, void *buf, size_t n, int peer, int64_t until) {
    for (;;) {
        if (!ready(fd, POLLIN, peer, until)) return -1;
        ssize_t got = recv(fd, buf, n, 0);
        if (got == 0) errno = EPIPE;
        if (got >= 0 || (errno != EAGAIN && errno != EINTR)) return got;
    }
}

static int read_all(int fd, uint8_t *p, size_t n, int64_t until) {
    while (n) {
        ssize_t r = receive(fd, p, n, -1, until);
        if (r <= 0) return 0;
        p += r;
        n -= (size_t)r;
    }
    return 1;
}

static int send_all(int fd, const void *data, size_t n, int peer, int64_t until) {
    const uint8_t *p = data;
    while (n && !stopping) {
        if (now_ms() >= until) { errno = ETIMEDOUT; return 0; }
        ssize_t sent = send(fd, p, n, 0);
        if (sent < 0 && errno == EINTR) continue;
        if (sent < 0 && errno == EAGAIN && ready(fd, POLLOUT, peer, until)) continue;
        if (sent <= 0) return 0;
        p += sent;
        n -= (size_t)sent;
    }
    return !n;
}

static void retire(Worker *w) {
    if (w->pid > 0) {
        close(w->fd);
        kill(w->pid, SIGKILL);
        while (waitpid(w->pid, NULL, 0) < 0 && errno == EINTR) {}
    }
    w->pid = 0;
    w->fd = -1;
}

static int launch(Worker *w, Mode mode) {
    int pair[2];
#ifdef __APPLE__
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, pair)) return 0;
#else
    if (socketpair(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, pair)) return 0;
#endif
    char *args[] = {pool.exe, mode == BROWSE ? "--worker" :
        mode == CDP ? "--cdp" : "--webdriver",
        pool.origin[0] ? "--origin" : NULL, pool.origin, NULL};
    posix_spawnattr_t attrs;
    posix_spawn_file_actions_t actions;
    if (pair[1] <= STDERR_FILENO || !nonblocking(pair[0]) || posix_spawnattr_init(&attrs)) goto fail;
    if (posix_spawn_file_actions_init(&actions)) {
        posix_spawnattr_destroy(&attrs);
        goto fail;
    }
    int rc = posix_spawn_file_actions_adddup2(&actions, pair[1], STDIN_FILENO) ||
             posix_spawn_file_actions_adddup2(&actions, pair[1], STDOUT_FILENO) ||
             posix_spawn_file_actions_addclose(&actions, pair[1]);
#ifdef __APPLE__
    if (!rc) rc = posix_spawnattr_setflags(&attrs, POSIX_SPAWN_CLOEXEC_DEFAULT);
#endif
    pid_t pid;
    if (!rc) rc = posix_spawn(&pid, pool.exe, &actions, &attrs, args, environ);
    posix_spawn_file_actions_destroy(&actions);
    posix_spawnattr_destroy(&attrs);
    if (rc) goto fail;
    close(pair[1]);
    w->pid = pid;
    w->fd = pair[0];
    w->mode = mode;
    return 1;
fail:
    close(pair[0]);
    close(pair[1]);
    return 0;
}

// A driver session reserves its slot across requests. A CDP socket retains its
// slot for the lifetime of the WebSocket. No lease is shared between clients.
static Worker *acquire(Mode mode, const char *sid, int64_t until, int *error) {
    *error = 503;
    while (!stopping && now_ms() < until) {
        Worker *w = NULL;
        int potential = 0;
        pthread_mutex_lock(&lock);
        for (int i = 0; i < pool.n; i++) {
            Worker *s = pool.slot + i;
            if (strcmp(s->sid, sid)) continue;
            potential++;
            if (!s->busy) { w = s; w->busy = 1; break; }
        }
        pthread_mutex_unlock(&lock);
        if (w) {
            if (!sid[0] && mode != BROWSE) retire(w);
            if (!w->pid && !launch(w, mode)) {
                pthread_mutex_lock(&lock);
                w->busy = 0;
                pthread_mutex_unlock(&lock);
                return NULL;
            }
            return w;
        }
        if (!potential) { if (*sid) *error = 404; return NULL; }
        usleep(1000);
    }
    return NULL;
}

static void release(Worker *w, int replace, const char *sid) {
    if (replace) {
        retire(w);
        if (!stopping) launch(w, BROWSE);
    }
    pthread_mutex_lock(&lock);
    if (replace) pool.replacements++;
    if (sid) strcpy(w->sid, sid);
    else if (replace) w->sid[0] = 0;
    w->last = now_ms();
    w->busy = 0;
    pthread_mutex_unlock(&lock);
}

static char *exchange_line(Worker *w, int client, char *input, int64_t until) {
    size_t n = strlen(input);
    input[n] = '\n';
    int ok = send_all(w->fd, input, n + 1, client, until);
    input[n] = 0;
    if (!ok) return NULL;
    size_t used = 0, cap = 4096;
    char *output = NULL;
    while (cap <= REPLY_LIMIT) {
        char *next = realloc(output, cap);
        if (!next) break;
        output = next;
        while (used < cap) {
            ssize_t got = receive(w->fd, output + used, cap - used, client, until);
            if (got <= 0 || memchr(output + used, 0, (size_t)got)) goto failed;
            char *end = memchr(output + used, '\n', (size_t)got);
            used += (size_t)got;
            if (!end) continue;
            if (end != output + used - 1) goto failed;
            *end = 0;
            return output;
        }
        cap *= 2;
    }
failed:
    free(output);
    return NULL;
}

// Keep each request to one line. Leave JSON syntax and schema to Blood.
static int json_line(char *p, size_t n) {
    int quoted = 0, escape = 0;
    if (memchr(p, 0, n)) return 0;
    for (size_t i = 0; i < n; i++) {
        if (p[i] == '\n' || p[i] == '\r') {
            if (quoted) return 0;
            p[i] = ' ';
        }
        if (escape) escape = 0;
        else if (quoted && p[i] == '\\') escape = 1;
        else if (p[i] == '"') quoted = !quoted;
    }
    p[n] = 0;
    while (*p == ' ' || *p == '\t') p++;
    return *p == '{' && !quoted;
}

#include "pool_ws.h"
#include "pool_http.h"

static void *serve_clients(void *arg) {
    (void)arg;
    while (!stopping) {
        int fd = -1;
        pthread_mutex_lock(&accept_lock);
        if (ready(pool.listener, POLLIN, -1, now_ms()+100)) {
#ifdef __APPLE__
            fd = accept(pool.listener, NULL, NULL);
#else
            fd = accept4(pool.listener, NULL, NULL, SOCK_CLOEXEC);
#endif
        }
        pthread_mutex_unlock(&accept_lock);
        if (fd < 0) continue;
        int status = nonblocking(fd) ? handle(fd) : 500;
        if (status) {
            const char *error = status == 504 ? "worker_timeout" : status == 502 ? "worker_failed" :
                status == 503 ? "pool_busy" : status == 403 ? "forbidden" : status == 413 ? "request_limit" :
                status == 415 ? "expected_json" : status == 404 ? "unknown_route" : "invalid_request";
            char msg[96];
            snprintf(msg, sizeof msg, "{\"error\":\"%s\"}", error);
            http_reply(fd,status,msg);
            // A header rejection can leave a request body in flight. Send FIN
            // first and briefly drain it so close does not reset the error reply.
            shutdown(fd, SHUT_WR);
            int64_t until = now_ms()+25;
            char discard[4096];
            while (receive(fd, discard, sizeof discard, -1, until) > 0) {}
        }
        close(fd);
    }
    return NULL;
}

static void maintain(void) {
    for (int i=0; i<pool.n && !stopping; i++) {
        Worker *w = pool.slot+i;
        pthread_mutex_lock(&lock);
        int replace = 0;
        if (!w->busy) {
            if (w->pid > 0 && waitpid(w->pid, NULL, WNOHANG) == w->pid) {
                close(w->fd);
                w->pid = 0;
                w->fd = -1;
            }
            if (!w->pid || (w->sid[0] && now_ms() - w->last > IDLE_MS)) {
                w->busy = 1;
                replace = 1;
            }
        }
        pthread_mutex_unlock(&lock);
        if (replace) release(w, 1, NULL);
    }
}

int32_t crimson_serve(uint32_t port, uint32_t workers, uint32_t timeout_ms,
                      const uint8_t *origin, uint64_t origin_len) {
    if (port > 65535 || !workers || workers > MAX_WORKERS || !timeout_ms || timeout_ms > 600000 ||
        origin_len >= sizeof pool.origin || (origin_len && (!origin || memchr(origin,0,origin_len)))) return 2;
    memset(&pool, 0, sizeof pool);
    if (origin_len) memcpy(pool.origin, origin, origin_len);
    pool.n = (int)workers;
    pool.timeout = (int)timeout_ms;
#ifdef __APPLE__
    uint32_t size = sizeof pool.exe;
    char exe[PATH_MAX];
    if (_NSGetExecutablePath(exe,&size) || !realpath(exe,pool.exe)) return 1;
#else
    strcpy(pool.exe, "/proc/self/exe");
#endif
    pool.listener = socket(AF_INET, SOCK_STREAM, 0);
    if (pool.listener < 0) return 1;
    struct sockaddr_in addr = { .sin_family=AF_INET, .sin_port=htons((uint16_t)port),
        .sin_addr.s_addr=htonl(INADDR_LOOPBACK) };
    socklen_t len = sizeof addr;
    int yes = 1;
    setsockopt(pool.listener, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof yes);
    if (fcntl(pool.listener,F_SETFD,FD_CLOEXEC) || !nonblocking(pool.listener) ||
        bind(pool.listener,(struct sockaddr *)&addr,sizeof addr) ||
        getsockname(pool.listener,(struct sockaddr *)&addr,&len) || listen(pool.listener,256)) {
        perror("crimson serve");
        close(pool.listener);
        return 1;
    }
    pool.port = ntohs(addr.sin_port);
    struct sigaction handler = {0}, old_int, old_term, old_pipe;
    sigemptyset(&handler.sa_mask);
    stopping = 0;
    handler.sa_handler = stop_server;
    sigaction(SIGINT,&handler,&old_int);
    sigaction(SIGTERM,&handler,&old_term);
    handler.sa_handler = SIG_IGN;
    sigaction(SIGPIPE,&handler,&old_pipe);
    pthread_t threads[MAX_WORKERS+2];
    int count = 0, status = 1;
    for (int i=0; i<pool.n; i++) if (!launch(pool.slot+i,BROWSE)) goto done;
    for (; count<pool.n+2; count++)
        if (pthread_create(&threads[count], NULL, serve_clients, NULL)) goto done;
    printf("http://127.0.0.1:%d\n",pool.port);
    fflush(stdout);
    while (!stopping) {
        usleep(100000);
        maintain();
    }
    status = 0;
done:
    stopping = 1;
    for (int i=0; i<count; i++) pthread_join(threads[i], NULL);
    for (int i=0; i<pool.n; i++) retire(pool.slot+i);
    close(pool.listener);
    sigaction(SIGPIPE,&old_pipe,NULL);
    sigaction(SIGTERM,&old_term,NULL);
    sigaction(SIGINT,&old_int,NULL);
    return status;
}
