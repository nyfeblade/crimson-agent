// Clone only a quiescent, single-threaded JSONL host. The parent sends
// the capability over its existing local Unix socket, never by pathname.
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdint.h>
#include <errno.h>
#include <unistd.h>
#include <signal.h>
#include <sys/socket.h>
#include <sys/wait.h>
#ifdef __APPLE__
#include <mach/mach.h>
#else
#include <dirent.h>
#endif

static int single_thread(void) {
#ifdef __APPLE__
    thread_act_array_t threads;
    mach_msg_type_number_t count;
    task_t self = mach_task_self();
    if (task_threads(self, &threads, &count) != KERN_SUCCESS) return 0;
    for (mach_msg_type_number_t i=0; i<count; i++) mach_port_deallocate(self, threads[i]);
    vm_deallocate(self, (vm_address_t)threads, count * sizeof(*threads));
    return count == 1;
#else
    DIR *dir = opendir("/proc/self/task");
    if (!dir) return 0;
    int n = 0;
    struct dirent *e;
    errno = 0;
    while ((e = readdir(dir))) if (e->d_name[0] != '.') n++;
    int ok = !errno && n == 1;
    closedir(dir);
    return ok;
#endif
}

static int pass_socket(int fd) {
    char marker = 'B';
    struct iovec io = {&marker, 1};
    union { struct cmsghdr align; char bytes[CMSG_SPACE(sizeof(int))]; } control = {0};
    struct msghdr msg = {0};
    msg.msg_iov = &io; msg.msg_iovlen = 1;
    msg.msg_control = control.bytes; msg.msg_controllen = sizeof(control.bytes);
    struct cmsghdr *c = CMSG_FIRSTHDR(&msg);
    c->cmsg_level = SOL_SOCKET;
    c->cmsg_type = SCM_RIGHTS;
    c->cmsg_len = CMSG_LEN(sizeof(int));
    __builtin_memcpy(CMSG_DATA(c), &fd, sizeof(fd));
    return sendmsg(STDOUT_FILENO, &msg, 0) == 1;
}

int32_t crimson_branch(void) {
    static pid_t workers[64];
    struct sockaddr_storage addr;
    socklen_t len = sizeof(addr);
    if (getpeername(1, (struct sockaddr *)&addr, &len) || addr.ss_family != AF_UNIX) return -1;
    if (!single_thread()) return -2;
    unsigned slot = 0;
    for (; slot < 64; slot++) {
        if (!workers[slot]) break;
        pid_t done = waitpid(workers[slot], NULL, WNOHANG);
        if (done > 0 || (done < 0 && errno == ECHILD)) break;
    }
    if (slot == 64) return -3;
    int pair[2];
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, pair)) return -1;
    pid_t pid = fork();
    if (!pid) {
        close(pair[0]);
        if (dup2(pair[1], 0) < 0 || dup2(pair[1], 1) < 0) _exit(1);
        close(pair[1]);
        return 0;
    }
    close(pair[1]);
    int sent = pid > 0 && pass_socket(pair[0]);
    close(pair[0]);
    if (pid > 0) workers[slot] = pid;
    return sent ? 1 : -1;
}
