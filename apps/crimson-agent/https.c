// Synchronous libcurl host bridge. Blood checks the exact origin before entry.
// Asset transfers share the same socket policy and request ceiling as navigation.
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <arpa/inet.h>
#include <curl/curl.h>
#include <dlfcn.h>
#include <errno.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

// Local replays and offline tools should not pay for a public TLS stack.
// The handle stays open for the process lifetime, with no URL-selected library.
static pthread_once_t once = PTHREAD_ONCE_INIT;
static int supports_http2;
static __typeof__(&curl_easy_init) easy_init;
static __typeof__(&curl_easy_setopt) easy_setopt;
static __typeof__(&curl_easy_perform) easy_perform;
static __typeof__(&curl_easy_getinfo) easy_getinfo;
static __typeof__(&curl_easy_cleanup) easy_cleanup;
static __typeof__(&curl_easy_reset) easy_reset;
static __typeof__(&curl_slist_append) slist_append;
static __typeof__(&curl_slist_free_all) slist_free;

static void load_https(void) {
#if defined(__APPLE__)
    void *lib = dlopen("/usr/lib/libcurl.4.dylib", RTLD_LOCAL | RTLD_LAZY | RTLD_FIRST);
#else
    void *lib = dlopen("libcurl.so.4", RTLD_LOCAL | RTLD_LAZY);
#endif
    if (!lib) return;
    __typeof__(&curl_version_info) info = dlsym(lib, "curl_version_info");
    const curl_version_info_data *version = info ? info(CURLVERSION_FIRST) : NULL;
    supports_http2 = version && (version->features & CURL_VERSION_HTTP2);
    easy_init = dlsym(lib, "curl_easy_init");
    easy_setopt = dlsym(lib, "curl_easy_setopt");
    easy_perform = dlsym(lib, "curl_easy_perform");
    easy_getinfo = dlsym(lib, "curl_easy_getinfo");
    easy_cleanup = dlsym(lib, "curl_easy_cleanup");
    easy_reset = dlsym(lib, "curl_easy_reset");
    slist_append = dlsym(lib, "curl_slist_append");
    slist_free = dlsym(lib, "curl_slist_free_all");
}

enum { BODY_LIMIT = 8 << 20, HEAD_LIMIT = 65536, TIMEOUT_MS = 4000 };
typedef struct { uint8_t *data; size_t len, cap; } Bytes;
typedef struct { Bytes body, headers; int failure; } Response;

// There is no suspension between receive and copy in the stdio host.
static _Thread_local Response reply;

// The synchronous worker owns one document load at a time. Bound the cache
// more tightly than the session so no connection survives a reply or fork.
static _Thread_local CURL *idle;
static _Thread_local char authority[320];

// One transfer owns this diagnostic. Never retain a URL, address or header.
// Return the last observed milestone when Blood releases the command's handle.
enum { NO_PHASE, BEFORE_SOCKET, CONNECTING, HANDSHAKE, REQUEST, RECEIVING };
static _Thread_local uint32_t timeout_phase;

enum { ASSET_MAX = 4 };
typedef struct {
    CURL *handle;
    char host[sizeof authority];
    const uint8_t *url;
    size_t length;
    int status;
    Response response;
} Asset;

static _Thread_local Asset *assets;
static _Thread_local unsigned asset_count;

// Move ownership before launching workers. A request may reuse only an
// anonymous connection to the same authority, regardless of its old lane.
// Keep explicit ports distinct. Never consult a sibling's active handle.
static CURL *take_idle(const char *host, size_t len) {
    if (!len || len >= sizeof authority) return NULL;
    if (idle && strlen(authority) == len && !memcmp(authority, host, len)) {
        CURL *h = idle;
        idle = NULL;
        return h;
    }
    for (unsigned i = 0; i < asset_count; i++) {
        Asset *a = assets + i;
        if (a->handle && strlen(a->host) == len && !memcmp(a->host, host, len)) {
            CURL *h = a->handle;
            a->handle = NULL;
            return h;
        }
    }
    return NULL;
}

uint32_t crimson_https_finish(void) {
    if (assets) {
        for (unsigned i = 0; i < ASSET_MAX; i++) {
            if (assets[i].handle) easy_cleanup(assets[i].handle);
            free(assets[i].response.body.data);
            free(assets[i].response.headers.data);
        }
        free(assets);
        assets = NULL;
        asset_count = 0;
    }
    if (idle) easy_cleanup(idle);
    idle = NULL;
    authority[0] = 0;
    uint32_t phase = timeout_phase;
    timeout_phase = NO_PHASE;
    return phase;
}

static void clear_reply(void) {
    free(reply.body.data);
    free(reply.headers.data);
    reply = (Response){0};
}

static size_t append(Bytes *b, const char *data, size_t n, size_t limit) {
    if (n > limit - b->len) { reply.failure = -2; return 0; }
    if (n + b->len > b->cap) {
        size_t cap = b->cap ? b->cap : 1024;
        while (cap < b->len + n) cap *= 2;
        void *p = realloc(b->data, cap);
        if (!p) { reply.failure = -1; return 0; }
        b->data = p;
        b->cap = cap;
    }
    if (n) memcpy(b->data + b->len, data, n);
    b->len += n;
    return n;
}
static size_t write_body(char *p, size_t size, size_t n, void *ctx) {
    (void)ctx;
    return size == 1 ? append(&reply.body, p, n, BODY_LIMIT) : 0;
}
static size_t write_header(char *p, size_t size, size_t n, void *ctx) {
    (void)ctx;
    if (size != 1) return 0;
    if (n >= 5 && !memcmp(p, "HTTP/", 5)) reply.headers.len = 0; // discard informational headers
    return append(&reply.headers, p, n, HEAD_LIMIT);
}

// Validate the actual socket destination on every address attempt. Exclude
// non-global ranges, including v4-mapped, translation and tunnel addresses.
static int public_ip(const struct sockaddr *addr) {
    if (addr->sa_family == AF_INET) {
        uint32_t ip = ntohl(((const struct sockaddr_in *)addr)->sin_addr.s_addr);
        unsigned a = ip >> 24, b = (ip >> 16) & 255, c = (ip >> 8) & 255;
        if (!a || a == 10 || a == 127 || a >= 224) return 0;
        if (a == 100 && b >= 64 && b <= 127) return 0;
        if (a == 169 && b == 254) return 0;
        if (a == 172 && b >= 16 && b <= 31) return 0;
        if (a == 192 && (b == 168 || (b == 0 && (c == 0 || c == 2)) || (b == 88 && c == 99))) return 0;
        if (a == 198 && (b == 18 || b == 19 || (b == 51 && c == 100))) return 0;
        return !(a == 203 && b == 0 && c == 113);
    }
    if (addr->sa_family != AF_INET6) return 0;
    const uint8_t *p = ((const struct sockaddr_in6 *)addr)->sin6_addr.s6_addr;
    if ((p[0] & 0xe0) != 0x20) return 0;
    if (p[0] == 0x20 && (p[1] == 2 || (p[1] == 1 && (p[2] < 2 || (p[2] == 0x0d && p[3] == 0xb8))))) return 0;
    return !(p[0] == 0x3f && (p[1] & 0xf0) == 0xf0);
}

enum { ADDRESS_DENIED = 1, REQUEST_STARTED = 2, SOCKET_ATTEMPTED = 4 };

static uint32_t timeout_at(CURL *h, int state, int reused) {
    if (reply.headers.len || reply.body.len) return RECEIVING;
    if (state & REQUEST_STARTED) return REQUEST;
    // A pooled connection may skip both resolution and connection setup.
    if (!(state & SOCKET_ATTEMPTED)) return reused ? NO_PHASE : BEFORE_SOCKET;
    curl_off_t connected = 0;
    if (easy_getinfo(h, CURLINFO_CONNECT_TIME_T, &connected) != CURLE_OK) return NO_PHASE;
    return connected > 0 ? HANDSHAKE : CONNECTING;
}

static curl_socket_t public_socket(void *ctx, curlsocktype purpose, struct curl_sockaddr *s) {
    // libcurl can try to reopen a stale pooled socket internally. A request
    // already admitted to the wire must never be replayed on a new socket.
    if (*(int *)ctx & REQUEST_STARTED) return CURL_SOCKET_BAD;
    if (purpose != CURLSOCKTYPE_IPCXN || !public_ip(&s->addr)) {
        *(int *)ctx |= ADDRESS_DENIED;
        return CURL_SOCKET_BAD;
    }
    *(int *)ctx |= SOCKET_ATTEMPTED;
    return socket(s->family, s->socktype, s->protocol);
}

// libcurl calls this after TLS verification, before sending the GET. Even
// a failure with no response bytes must never replay a one-use URL.
static int before_request(void *ctx, char *remote, char *local, int port, int local_port) {
    (void)remote; (void)local; (void)port; (void)local_port;
    if (*(int *)ctx & REQUEST_STARTED) return CURL_PREREQFUNC_ABORT;
    *(int *)ctx |= REQUEST_STARTED;
    return CURL_PREREQFUNC_OK;
}

// A transient socket error can leave enough time for one fresh connection.
// Keep the full deadline for slow handshakes and never restart a transfer.
static CURLcode perform_get(CURL *h, int *attempt) {
    struct timespec start, now;
    int timed = clock_gettime(CLOCK_MONOTONIC, &start) == 0;
    CURLcode result = easy_perform(h);
    if (result != CURLE_COULDNT_CONNECT || (*attempt & (ADDRESS_DENIED | REQUEST_STARTED)) || !timed ||
        reply.failure || reply.headers.len || reply.body.len) return result;
    long reason, sent;
    if (easy_getinfo(h, CURLINFO_OS_ERRNO, &reason) != CURLE_OK ||
        (reason != ETIMEDOUT && reason != ECONNRESET && reason != ECONNABORTED &&
         reason != ENETRESET && reason != EHOSTUNREACH && reason != ENETUNREACH) ||
        easy_getinfo(h, CURLINFO_REQUEST_SIZE, &sent) != CURLE_OK || sent != 0 ||
        clock_gettime(CLOCK_MONOTONIC, &now) != 0) return result;
    int64_t elapsed = (now.tv_sec - start.tv_sec) * INT64_C(1000000000) + now.tv_nsec - start.tv_nsec;
    long left = TIMEOUT_MS - (long)((elapsed + 999999) / 1000000);
    if (left < 150 || left > TIMEOUT_MS ||
        easy_setopt(h, CURLOPT_TIMEOUT_MS, left) != CURLE_OK) return result;
    *attempt = 0;
    return easy_perform(h);
}

// One synchronous worker, one rolling budget across all HTTPS grants.
// A burst of imported modules can fill the window. Wait once for the oldest
// slot before issuing a GET. Never queue a POST or replay a sent request.
static int reserve_request_slot(int may_wait) {
    static struct timespec samples[16];
    static unsigned next;
    struct timespec now;
    if (clock_gettime(CLOCK_MONOTONIC, &now)) return -1;
    const struct timespec prev = samples[next];
    if ((prev.tv_sec || prev.tv_nsec) && now.tv_sec - prev.tv_sec <= 1) {
        int64_t remaining = (prev.tv_sec + 1 - now.tv_sec) * INT64_C(1000000000)
                          + prev.tv_nsec - now.tv_nsec;
        if (remaining > 0) {
            if (!may_wait || remaining > 1000000000) return -6;
            const struct timespec delay = {remaining / 1000000000, remaining % 1000000000};
            if (nanosleep(&delay, NULL) || clock_gettime(CLOCK_MONOTONIC, &now)) return -6;
            if (now.tv_sec < prev.tv_sec + 1 ||
                (now.tv_sec == prev.tv_sec + 1 && now.tv_nsec < prev.tv_nsec)) return -6;
        }
    }
    samples[next] = now;
    next = (next + 1) % (sizeof(samples) / sizeof(samples[0]));
    return 0;
}

int32_t crimson_https_start(const uint8_t *src, uint64_t n, const uint8_t *cookie,
                            uint64_t len, const uint8_t *fields, uint64_t size,
                            uint32_t post, uint32_t resource, const uint8_t *payload, uint64_t payload_len,
                            uint64_t *body, uint64_t *head) {
    clear_reply();
    timeout_phase = NO_PHASE;
    if (n < 9 || n > 8192 || memcmp(src,"https://",8) || memchr(src,0,n)) return -1;
    if (len > 32768 || size > 16384 || payload_len > 262144) return -2;
    if (post > 1 || (payload_len && (!post || !payload))) return -1;
    for (uint64_t i = 0; i < len; i++) if (cookie[i] < 32 || cookie[i] == 127) return -1;
    // All asset lanes spend from the same rolling window. Only admission
    // is serialized, so DNS, TLS and the transfers can overlap.
    static pthread_mutex_t admission = PTHREAD_MUTEX_INITIALIZER;
    pthread_mutex_lock(&admission);
    int slot = reserve_request_slot(post == 0);
    pthread_mutex_unlock(&admission);
    if (slot) return slot;
    char url[8193];
    memcpy(url,src,n);
    url[n] = 0;
    pthread_once(&once, load_https);
    if (!easy_init || !easy_setopt || !easy_perform || !easy_getinfo || !easy_cleanup) return -1;
    // Only the host loader can opt in. No script headers, cookies or POST
    // payloads enter the cache. Separate authorities even for HTTP/2 peers
    // with a shared certificate. CURL's own origin checks remain in force.
    size_t host_len = strcspn(url + 8, "/?#");
    int reuse = resource == 1 && !post && !len && easy_reset &&
                host_len && host_len < sizeof(authority);
    CURL *h = reuse ? take_idle(url + 8, host_len) : NULL;
    if (!reuse && (idle || assets)) crimson_https_finish();
    if (idle) { easy_cleanup(idle); idle = NULL; }
    int reused = h != NULL;
    if (!h) h = easy_init();
    if (!h) return -1;
    int rc = -1;
    long status = 0;
    int attempt = 0;
#define SET(key, value) if (easy_setopt(h, CURLOPT_##key, value) != CURLE_OK) goto done
    struct curl_slist *headers = NULL;
    char *cookies = NULL;
    if (reuse) {
        SET(MAXCONNECTS, 1L);
        SET(MAXAGE_CONN, 5L);
    }
    if (size) {
        if (!slist_append || !slist_free || fields[size - 1] != '\n') goto done;
        char line[8192 + 128 + 3];
        size_t used = 0;
        for (size_t i = 0; i < size; i++) {
            if (fields[i] != '\n') {
                if (used == sizeof(line) - 1 || fields[i] < 32 || fields[i] == 127) goto done;
                line[used++] = (char)fields[i];
                continue;
            }
            if (!used) goto done;
            line[used] = 0;
            struct curl_slist *next = slist_append(headers, line);
            if (!next) goto done;
            headers = next;
            used = 0;
        }
        SET(HTTPHEADER, headers);
    }
    if (len) {
        cookies = malloc(len + 1);
        if (!cookies) goto done;
        memcpy(cookies, cookie, len);
        cookies[len] = 0;
        SET(COOKIE, cookies);
    }
    if (post) {
        SET(POSTFIELDSIZE, (long)payload_len);
        SET(POSTFIELDS, payload_len ? (const char *)payload : "");
    }
    SET(URL, url);
    SET(PROTOCOLS_STR, "https");
    SET(DISALLOW_USERNAME_IN_URL, 1L);
    SET(FOLLOWLOCATION, 0L);
    SET(PROXY, "");
    SET(SSLVERSION, (long)CURL_SSLVERSION_TLSv1_2);
    if (supports_http2) {
        // Negotiate h2 over TLS when available. Never assume peer support.
        SET(HTTP_VERSION, (long)CURL_HTTP_VERSION_2TLS);
    }
    SET(SSL_VERIFYHOST, 2L);
    SET(SSL_VERIFYPEER, 1L);
    SET(OPENSOCKETFUNCTION, public_socket);
    SET(OPENSOCKETDATA, &attempt);
    SET(PREREQFUNCTION, before_request);
    SET(PREREQDATA, &attempt);
    SET(NOSIGNAL, 1L);
    SET(TIMEOUT_MS, (long)TIMEOUT_MS);
    SET(HAPPY_EYEBALLS_TIMEOUT_MS, 150L);
    SET(DNS_CACHE_TIMEOUT, 0L);
    SET(ACCEPT_ENCODING, "");
    SET(USERAGENT, "Crimson-Agent/0.4.6-dev");
    SET(WRITEFUNCTION, write_body);
    SET(HEADERFUNCTION, write_header);
#undef SET
    CURLcode result = post ? easy_perform(h) : perform_get(h, &attempt);
    if (result == CURLE_OK && easy_getinfo(h, CURLINFO_RESPONSE_CODE, &status) == CURLE_OK &&
        status >= 100 && status <= 599) {
        // Never follow a redirect. Keep ambiguous POST outcomes non-retryable.
        rc = status >= 300 && status < 400 ? (post ? -1 : -7) : (int)status;
    } else if (reply.failure) rc = reply.failure;
    else if (result == CURLE_OPERATION_TIMEDOUT) {
        timeout_phase = timeout_at(h, attempt, reused);
        rc = -3;
    }
    else if (result == CURLE_PEER_FAILED_VERIFICATION || result == CURLE_SSL_CONNECT_ERROR) rc = -4;
    else if (result == CURLE_COULDNT_RESOLVE_HOST) rc = -5;
done:
    if (reuse && rc >= 200 && rc < 300) {
        // Release every option and pointer (headers, callbacks, URL) before
        // freeing the transfer's storage. We never enable curl's cookie jar.
        easy_reset(h);
        memcpy(authority, url + 8, host_len);
        authority[host_len] = 0;
        idle = h;
    } else easy_cleanup(h);
    if (headers) slist_free(headers);
    free(cookies);
    if (rc < 0) clear_reply();
    *body = reply.body.len;
    *head = reply.headers.len;
    return rc;
}

int32_t crimson_https_copy(uint8_t *body, uint64_t n, uint8_t *head, uint64_t m) {
    int ok = n == reply.body.len && m == reply.headers.len;
    if (ok && n) memcpy(body, reply.body.data, n);
    if (ok && m) memcpy(head, reply.headers.data, m);
    clear_reply();
    return ok;
}

// A public asset group is synchronous from Blood's perspective. Each worker
// exclusively owns its handle until joined. Keep no pointer into Blood memory.
static void *asset_get(void *ctx) {
    Asset *a = ctx;
    idle = a->handle;
    memcpy(authority, a->host, sizeof authority);
    uint64_t body, head;
    a->status = crimson_https_start(a->url, a->length, NULL, 0, NULL, 0,
                                   0, 1, NULL, 0, &body, &head);
    a->response = reply;
    reply = (Response){0};
    a->handle = idle;
    memcpy(a->host, authority, sizeof authority);
    idle = NULL;
    authority[0] = 0;
    return NULL;
}

int32_t crimson_https_batch(const uint8_t *urls, uint64_t size, uint32_t count) {
    if (!urls || !count || count > ASSET_MAX || size > count * 8193u) return 0;
    size_t offsets[ASSET_MAX], lengths[ASSET_MAX], start = 0;
    for (uint32_t i = 0; i < count; ++i) {
        const uint8_t *end = memchr(urls + start, '\n', size - start);
        if (!end) return 0;
        size_t n = end - (urls + start);
        if (n < 9 || n > 8192 || memcmp(urls + start, "https://", 8)) return 0;
        for (size_t j = start; j < start + n; j++)
            if (urls[j] <= 32 || urls[j] == 127 || urls[j] == '\\') return 0;
        offsets[i] = start;
        lengths[i] = n;
        start += n + 1;
    }
    if (start != size) return 0;
    if (!assets && !(assets = calloc(ASSET_MAX, sizeof *assets))) return 0;
    // A different origin can occupy the same slot on the next batch.
    // Claim matches from all previous slots before retiring unused handles.
    CURL *matched[ASSET_MAX] = {0};
    size_t hosts[ASSET_MAX];
    for (unsigned i = 0; i < count; ++i) {
        const char *host = (const char *)urls + offsets[i] + 8;
        size_t len = 0;
        while (len < lengths[i] - 8 && !strchr("/?#", host[len])) len++;
        hosts[i] = len;
        matched[i] = take_idle(host, len);
    }
    if (idle) { easy_cleanup(idle); idle = NULL; }
    for (unsigned i = 0; i < asset_count; ++i) {
        Asset *a = assets + i;
        if (a->handle) easy_cleanup(a->handle);
        free(a->response.body.data);
        free(a->response.headers.data);
        *a = (Asset){0};
    }
    // Detach the group while transfers are active. The calling thread uses
    // the same isolated TLS slot as any other worker. Its cleanup must not
    // inspect or free the outstanding group, even without curl_easy_reset.
    Asset *batch = assets;
    assets = NULL;
    asset_count = 0;
    uint32_t phase = timeout_phase;
    pthread_t workers[ASSET_MAX];
    unsigned launched = 0;
    for (unsigned i = 0; i < count; ++i) {
        Asset *a = batch + i;
        a->status = -1;
        a->length = lengths[i];
        a->url = urls + offsets[i];
        a->handle = matched[i];
        if (a->handle) {
            memcpy(a->host, a->url + 8, hosts[i]);
            a->host[hosts[i]] = 0;
        }
        // The caller runs the final transfer. A lone URL needs no worker.
        if (i + 1 == count) asset_get(a);
        else if (pthread_create(&workers[i], NULL, asset_get, a) == 0) launched |= 1u << i;
    }
    for (unsigned i = 0; i < count; ++i) {
        if ((launched & (1u << i)) && pthread_join(workers[i], NULL)) abort();
        batch[i].url = NULL;
    }
    timeout_phase = phase;
    assets = batch;
    asset_count = count;
    return 1;
}

int32_t crimson_https_take(uint32_t index, uint64_t *body, uint64_t *head) {
    clear_reply();
    if (index >= asset_count) return -1;
    Asset *a = assets + index;
    reply = a->response;
    a->response = (Response){0};
    *body = reply.body.len;
    *head = reply.headers.len;
    int status = a->status;
    a->status = -1;
    return status;
}

// Enter only after the runtime has initialized and before accepting any input.
// No process launch, network, or general filesystem grants are required for
// inline HTML on inherited stdio. Unsupported platforms fail closed.
int32_t crimson_restrict_offline(void) {
#ifdef __APPLE__
    void *lib = dlopen("/usr/lib/libsandbox.1.dylib", RTLD_LOCAL | RTLD_LAZY);
    if (!lib) return -1;
    int (*apply)(const char *, uint64_t, char **) = dlsym(lib, "sandbox_init");
    if (!apply) return -1;
    return apply("(version 1)(deny default)(allow sysctl-read)"
                 "(allow signal (target self))"
                 "(allow file-read* (literal \"/dev/urandom\") (literal \"/dev/random\"))",
                 0, NULL);
#else
    return -1;
#endif
}
