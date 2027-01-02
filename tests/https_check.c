// Build with clang -std=c11 -Wall -Wextra -Werror -I apps/crimson-agent tests/https_check.c -o https_check
// The only actual URL is loopback and the public socket filter must reject it.
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <assert.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>
static int64_t simulated_ns;
static int clock_failure;
static int fake_clock(clockid_t id, struct timespec *now) {
    assert(id == CLOCK_MONOTONIC);
    if (clock_failure) return -1;
    now->tv_sec = 200 + simulated_ns / 1000000000;
    now->tv_nsec = simulated_ns % 1000000000;
    return 0;
}
static int sleep_calls, interrupted;
static int fake_sleep(const struct timespec *delay, struct timespec *left) {
    (void)left;
    sleep_calls++;
    assert(delay->tv_nsec >= 0 && delay->tv_nsec < 1000000000);
    if (interrupted) return -1;
    simulated_ns += delay->tv_sec * INT64_C(1000000000) + delay->tv_nsec;
    return 0;
}
#define nanosleep fake_sleep
#define clock_gettime fake_clock
#include "https.c"
#undef clock_gettime
#undef nanosleep

static int calls, closed, no_info, fail_timeout, simulate_send;
static long reason, bytes, timeout, http_status = 302;
static int64_t elapsed;
static curl_off_t connected_us;
static CURLcode first, second;
static CURLcode mock_perform(CURL *h) {
    (void)h;
    calls++;
    if (simulate_send) assert(before_request(&closed, NULL, NULL, 0, 0) == CURL_PREREQFUNC_OK);
    if (calls==1) simulated_ns+=elapsed;
    return calls==1 ? first : second;
}
static CURLcode mock_option(CURL *h, CURLoption key, ...) {
    (void)h;
    assert(key == CURLOPT_TIMEOUT_MS);
    va_list args;
    va_start(args, key);
    timeout = va_arg(args, long);
    va_end(args);
    return fail_timeout ? CURLE_FAILED_INIT : CURLE_OK;
}
static int saw_length, saw_data, saw_minimum, saw_host, saw_peer, saw_h2, saw_agent;
static CURLcode inspect_post(CURL *h, CURLoption key, ...) {
    (void)h;
    va_list args;
    va_start(args,key);
    if (key==CURLOPT_SSLVERSION) { assert(va_arg(args,long)==CURL_SSLVERSION_TLSv1_2); saw_minimum++; }
    if (key==CURLOPT_SSL_VERIFYHOST) { assert(va_arg(args,long)==2); saw_host++; }
    if (key==CURLOPT_SSL_VERIFYPEER) { assert(va_arg(args,long)==1); saw_peer++; }
    if (key==CURLOPT_HTTP_VERSION) { assert(va_arg(args,long)==CURL_HTTP_VERSION_2TLS); saw_h2++; }
    if (key==CURLOPT_USERAGENT) { assert(!strcmp(va_arg(args,const char *),"Crimson-Agent/0.4.6-dev")); saw_agent++; }
    if (key==CURLOPT_POSTFIELDSIZE) { assert(va_arg(args,long)==3); saw_length++; }
    if (key==CURLOPT_POSTFIELDS) { assert(!memcmp(va_arg(args,const char *),"a\0b",3)); saw_data++; }
    va_end(args);
    return CURLE_OK;
}

static CURLcode mock_info(CURL *h, CURLINFO kind, ...) {
    (void)h;
    va_list args;
    va_start(args,kind);
    if (kind == CURLINFO_CONNECT_TIME_T) {
        *va_arg(args, curl_off_t *) = connected_us;
        va_end(args);
        return no_info ? CURLE_UNKNOWN_OPTION : CURLE_OK;
    }
    long *value = va_arg(args,long *);
    if (kind == CURLINFO_RESPONSE_CODE) *value=http_status;
    else if (kind == CURLINFO_OS_ERRNO) *value=reason;
    else { assert(kind==CURLINFO_REQUEST_SIZE); *value=bytes; }
    va_end(args);
    return no_info ? CURLE_UNKNOWN_OPTION : CURLE_OK;
}
static void reset(void) {
    calls=closed=no_info=fail_timeout=simulate_send=clock_failure=0;
    bytes=timeout=0;
    reason=ETIMEDOUT;
    simulated_ns=987654321;
    elapsed=2345000001;
    first=CURLE_COULDNT_CONNECT;
    second=CURLE_OK;
    clear_reply();
}
static void expect_one(void) {
    assert(perform_get(NULL, &closed)==first);
    assert(calls==1);
}
// Keep real option/reset lifetimes and replace only I/O. Counting fresh
// handles catches cross-command reuse even when malloc recycles an address.
static __typeof__(&curl_easy_init) real_init;
static __typeof__(&curl_easy_reset) real_reset;
static __typeof__(&curl_easy_cleanup) real_cleanup;
static int created, discarded, cleared;
static CURL *count_init(void) { created++; return real_init(); }
static void count_reset(CURL *h) { cleared++; real_reset(h); }
static void count_cleanup(CURL *h) { discarded++; real_cleanup(h); }

static int resource_get(const char *url, const char *cookie, const char *fields, int resource) {
    uint64_t n=0,m=0;
    return crimson_https_start((const uint8_t *)url,strlen(url),
        (const uint8_t *)cookie,strlen(cookie),(const uint8_t *)fields,strlen(fields),
        0,resource,NULL,0,&n,&m);
}

static void check_resource_lifetime(void) {
    const char *url="https://assets.example.test/a.js";
    reset();
    simulated_ns=INT64_C(4000000000);
    elapsed=0;
    first=second=CURLE_OK;
    http_status=200;
    real_init=easy_init; real_cleanup=easy_cleanup; real_reset=easy_reset;
    easy_init=count_init; easy_cleanup=count_cleanup; easy_reset=count_reset;
    assert(resource_get(url,"","Origin: https://shop.example.test\n",1)==200);
    assert(resource_get("https://assets.example.test/b.css","","",1)==200);
    assert(idle && created==1 && cleared==2 && discarded==0);
    assert(resource_get("https://images.example.test/a.js","","",1)==200);
    assert(idle && created==2 && discarded==1);
    url="https://images.example.test:443/a.js";
    assert(resource_get(url,"","",1)==200);
    assert(idle && created==3 && discarded==2);
    crimson_https_finish();
    crimson_https_finish();
    assert(!idle && !authority[0] && discarded==3);

    // A second command requesting the identical URL must acquire a fresh
    // handle. A hostname change here would mask missing command cleanup.
    assert(resource_get(url,"","",1)==200 && created==4 && discarded==3);
    assert(resource_get(url,"sid=test","",1)==200 && !idle && created==5);
    assert(resource_get(url,"","",1)==200);
    assert(resource_get(url,"","HX-Test: custom\n",0)==200 && !idle && created==7);
    assert(resource_get(url,"","",1)==200);
    uint64_t n=0,m=0;
    assert(crimson_https_start((const uint8_t *)url,strlen(url),NULL,0,NULL,0,1,1,
                                (const uint8_t *)"x",1,&n,&m)==200);
    assert(!idle && created==9 && discarded==9);

    assert(resource_get(url,"","",1)==200);
    second=CURLE_OPERATION_TIMEDOUT;
    assert(resource_get(url,"","",1)==-3 && !idle && created==10);
    second=CURLE_OK;
    http_status=429;
    assert(resource_get(url,"","",1)==429 && !idle);
    easy_reset=NULL;
    http_status=200;
    assert(resource_get(url,"","",1)==200 && !idle);
    assert(created==discarded && calls==14);
    easy_init=real_init; easy_cleanup=real_cleanup; easy_reset=real_reset;
    puts("PASS request-only HTTPS reuse, credential isolation, errors, origin changes and fresh fallback");
}

// Give each worker a different synthetic body. The only intentionally
// failed lane must stay in its original slot, with no data from its peers.
static _Thread_local char resource_id;
static CURLcode asset_option(CURL *h, CURLoption key, ...) {
    (void)h;
    assert(key != CURLOPT_COOKIE && key != CURLOPT_HTTPHEADER && key != CURLOPT_POSTFIELDS);
    if (key == CURLOPT_URL) {
        va_list ap;
        va_start(ap, key);
        const char *url = va_arg(ap, char *);
        resource_id = url[strlen(url)-1];
        va_end(ap);
    }
    return CURLE_OK;
}
static CURLcode asset_perform(CURL *h) {
    (void)h;
    assert(resource_id >= 'A' && resource_id <= 'D');
    if (resource_id == 'B') return CURLE_COULDNT_RESOLVE_HOST;
    assert(write_body(&resource_id, 1, 1, NULL) == 1);
    return CURLE_OK;
}
static void check_assets(void) {
    static const uint8_t lines[] = "https://cdn.example/A\nhttps://cdn.example/B\n"
        "https://other.example/C\nhttps://cdn.example/D\n";
    easy_setopt = asset_option;
    easy_perform = asset_perform;
    http_status = 200;
    uint64_t n = 0, m = 0;
    assert(!crimson_https_batch(lines,sizeof lines-1,3));
    assert(!crimson_https_batch(lines,sizeof lines-2,4));
    assert(!crimson_https_batch(lines,sizeof lines-1,5));
    assert(!crimson_https_batch((const uint8_t *)"http://x/\n",10,1));
    for (unsigned round = 0; round < 2; round++) {
        assert(crimson_https_batch(lines,sizeof lines-1,4) == 1);
        for (int i=3; i>=0; i--) {
            int rc = crimson_https_take(i,&n,&m);
            if (i==1) { assert(rc == -5 && !n && !m); continue; }
            uint8_t id;
            assert(rc == 200 && n==1 && !m);
            assert(crimson_https_copy(&id,1,NULL,0) && id == 'A'+i);
            assert(crimson_https_take(i,&n,&m) == -1);
        }
    }
    crimson_https_finish();
    assert(!assets && !asset_count && crimson_https_take(0,&n,&m) == -1);
    puts("PASS bounded anonymous HTTPS batches, ordered slots, failed transfers and cleanup");
}

// Keep the real handles, replacing only the network. Sharing requires an
// exact authority match in both directions, including the explicit port.
static void check_lane_reuse(__typeof__(&curl_easy_setopt) real_setopt_for_credentials) {
    static const uint8_t ab[] = "https://cdn.example/A\nhttps://img.example/C\n";
    static const uint8_t ba[] = "https://img.example/C\nhttps://cdn.example/D\n";
    static const uint8_t single[] = "https://cdn.example:443/A\n";
    uint64_t n, m;
    assert(resource_get("https://cdn.example/D","","",1)==200);
    CURL *doc=idle;
    assert(doc && crimson_https_batch(ab,sizeof ab-1,2));
    CURL *img=assets[1].handle;
    assert(!idle && assets[0].handle==doc && img && img!=doc);
    assert(crimson_https_batch(ba,sizeof ba-1,2));
    assert(assets[0].handle==img && assets[1].handle==doc);
    assert(resource_get("https://cdn.example/A","","",1)==200);
    assert(idle==doc && !assets[1].handle);
    assert(take_idle("cdn.example:443",15)==NULL && idle==doc);
    assert(crimson_https_batch(single,sizeof single-1,1));
    assert(!idle && asset_count==1 && assets[0].handle &&
           !strcmp(assets[0].host,"cdn.example:443"));
    // Curl without easy_reset must leave valid response bytes and no pool.
    easy_reset=NULL;
    assert(crimson_https_batch(ab,sizeof ab-1,2));
    assert(!assets[0].handle && !assets[1].handle);
    assert(crimson_https_take(1,&n,&m)==200 && n==1 && !m);
    easy_reset=real_reset;
    http_status=302;
    assert(crimson_https_batch(single,sizeof single-1,1));
    assert(crimson_https_take(0,&n,&m)==-7 && !n && !m && !assets[0].handle);
    http_status=200;
    assert(crimson_https_batch(single,sizeof single-1,1));
    assert(assets[0].handle);
    easy_setopt=real_setopt_for_credentials;
    easy_perform=mock_perform;
    first=second=CURLE_OK;
    assert(resource_get("https://cdn.example:443/D","sid=local","",1)==200);
    assert(!idle && !assets && !asset_count);
    crimson_https_finish();
    puts("PASS anonymous same-authority handoff, reordered lanes, redirects, missing reset and cookie isolation");
}

int main(void) {
    const char *url="https://127.0.0.1:9443/";
    uint64_t a=1,b=1;
    assert(crimson_https_start((const uint8_t *)url,strlen(url),NULL,0,NULL,0,0,0,NULL,0,&a,&b)==-1);
    assert(easy_perform && easy_setopt && easy_getinfo && !a && !b);
    __typeof__(&curl_easy_setopt) real_setopt=easy_setopt;
    easy_perform=mock_perform;
    easy_setopt=mock_option;
    easy_getinfo=mock_info;
    reset();
    assert(perform_get(NULL,&closed)==CURLE_OK);
    assert(calls==2 && timeout==1654);
    reset(); closed=SOCKET_ATTEMPTED;
    assert(perform_get(NULL,&closed)==CURLE_OK && calls==2 && !closed);
    reset(); closed=SOCKET_ATTEMPTED | ADDRESS_DENIED; expect_one();
    reset(); closed=SOCKET_ATTEMPTED | REQUEST_STARTED; expect_one();
    reset(); second=CURLE_COULDNT_CONNECT;
    assert(perform_get(NULL,&closed)==CURLE_COULDNT_CONNECT && calls==2);
    reset(); second=CURLE_OPERATION_TIMEDOUT;
    assert(perform_get(NULL,&closed)==CURLE_OPERATION_TIMEDOUT && calls==2);
    reset(); elapsed=3850000000;
    assert(perform_get(NULL,&closed)==CURLE_OK && timeout==150);
    reset(); elapsed=3850000001; expect_one();
    reset(); elapsed=4000000000; expect_one();
    reset(); elapsed=3999000000; first=CURLE_OK; simulate_send=1; expect_one();
    reset(); reason=ECONNREFUSED; expect_one();
    reset(); reason=0; expect_one();
    reset(); clock_failure=1; expect_one();
    reset(); no_info=1; expect_one();
    reset(); fail_timeout=1; expect_one();
    reset(); simulate_send=1; expect_one();
    reset(); bytes=99; expect_one();
    reset(); reply.failure=-2; expect_one();
    reset(); write_header("HTTP/2 429\r\n",1,12,NULL); expect_one();
    reset(); write_body("x",1,1,NULL); expect_one();
    reset(); struct curl_sockaddr bad={0};
    bad.addr.sa_family=AF_INET;
    struct sockaddr_in *v4=(struct sockaddr_in *)&bad.addr;
    v4->sin_addr.s_addr=htonl(0x7f000001);
    assert(public_socket(&closed,CURLSOCKTYPE_IPCXN,&bad)==CURL_SOCKET_BAD);
    expect_one();
    CURLcode denied[]={CURLE_OK,CURLE_OPERATION_TIMEDOUT,CURLE_SSL_CONNECT_ERROR,
        CURLE_PEER_FAILED_VERIFICATION,CURLE_COULDNT_RESOLVE_HOST,CURLE_HTTP_RETURNED_ERROR,
        CURLE_SEND_ERROR,CURLE_RECV_ERROR,CURLE_PARTIAL_FILE,CURLE_GOT_NOTHING};
    for (size_t i=0;i<sizeof(denied)/sizeof(*denied);i++) {
        reset(); first=denied[i]; expect_one();
    }
    // Use a simulated transient error. A dispatched POST is never replayed.
    reset();
    easy_setopt=inspect_post;
    supports_http2=1;
    const uint8_t payload[]={'a',0,'b'};
    assert(crimson_https_start((const uint8_t *)url,strlen(url),NULL,0,NULL,0,1,0,payload,3,&a,&b)==-1);
    assert(calls==1 && saw_length==1 && saw_data==1);
    assert(crimson_https_start((const uint8_t *)url,strlen(url),NULL,0,NULL,0,1,0,payload,262145,&a,&b)==-2);
    assert(calls==1);
    assert(saw_minimum==1 && saw_host==1 && saw_peer==1 && saw_h2==1 && saw_agent==1);
    supports_http2=0;
    reset(); first=CURLE_OPERATION_TIMEDOUT;
    assert(crimson_https_start((const uint8_t *)url,strlen(url),NULL,0,NULL,0,0,0,NULL,0,&a,&b)==-3);
    assert(calls==1 && saw_minimum==2 && saw_host==2 && saw_peer==2 && saw_h2==1 && saw_agent==2);
    assert(!a && !b && crimson_https_finish()==BEFORE_SOCKET);
    assert(crimson_https_finish()==NO_PHASE);
    assert(timeout_at(NULL,0,1)==NO_PHASE);
    assert(timeout_at(NULL,SOCKET_ATTEMPTED,0)==CONNECTING);
    connected_us=900;
    assert(timeout_at(NULL,SOCKET_ATTEMPTED,0)==HANDSHAKE);
    no_info=1;
    assert(timeout_at(NULL,SOCKET_ATTEMPTED,0)==NO_PHASE);
    assert(timeout_at(NULL,REQUEST_STARTED,1)==REQUEST);
    write_header("HTTP/2 200",1,10,NULL);
    assert(timeout_at(NULL,REQUEST_STARTED,0)==RECEIVING);
    clear_reply();
    write_body("x",1,1,NULL);
    assert(timeout_at(NULL,REQUEST_STARTED,0)==RECEIVING);
    reset(); first=CURLE_OK;
    assert(crimson_https_start((const uint8_t *)url,strlen(url),NULL,0,NULL,0,0,0,NULL,0,&a,&b)==-7);
    assert(calls==1 && !a && !b);
    int attempt=0;
    assert(before_request(&attempt,NULL,NULL,0,0)==CURL_PREREQFUNC_OK);
    assert(before_request(&attempt,NULL,NULL,0,0)==CURL_PREREQFUNC_ABORT);
    assert(public_socket(&attempt,CURLSOCKTYPE_IPCXN,&bad)==CURL_SOCKET_BAD);
    assert(attempt==REQUEST_STARTED);
    easy_setopt=real_setopt;
    check_resource_lifetime();
    simulated_ns = INT64_C(10000000000);
    for (int i = 0; i < 16; i++) assert(reserve_request_slot(1) == 0);
    assert(sleep_calls == 0 && reserve_request_slot(0) == -6);
    assert(reserve_request_slot(1) == 0 && sleep_calls == 1);
    assert(simulated_ns == INT64_C(11000000000));
    for (int i = 0; i < 15; i++) assert(reserve_request_slot(0) == 0);
    simulated_ns += 400000001;
    interrupted = 1;
    assert(reserve_request_slot(1) == -6 && reserve_request_slot(0) == -6);
    interrupted = 0;
    assert(reserve_request_slot(1) == 0 && simulated_ns == INT64_C(12000000000));
    assert(sleep_calls == 3);
    check_assets();
    check_lane_reuse(real_setopt);
    puts("PASS rolling ceiling, bounded GET wait, interruption and immediate POST rejection");
    puts("PASS TLS minimum, verifier settings, HTTP/2 capability and client identity");
    puts("PASS mocked HTTPS POST payload, cap and no reconnect");
    puts("PASS socket policy, shared 4 s deadline, one reconnect maximum, TLS/DNS/HTTP/partial-response and post-handshake replay guards");
}
