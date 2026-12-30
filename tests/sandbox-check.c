// Exercise the same restriction as the interactive process, on a temporary file.
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <sys/wait.h>
int crimson_restrict_offline(void);
int main(void) {
    char name[] = "/tmp/crimson-offline.XXXXXX";
    int fd = mkstemp(name);
    assert(fd >= 0);
    close(fd);
    pid_t pid = fork();
    assert(pid >= 0);
    if (!pid) {
        assert(crimson_restrict_offline() == 0);
        assert(open(name, O_RDONLY) == -1 && (errno==EACCES || errno==EPERM));
        assert(open(name, O_WRONLY) == -1 && (errno==EACCES || errno==EPERM));
        int sock = socket(AF_INET,SOCK_STREAM,0);
        if (sock >= 0) {
            struct sockaddr_in addr={0};
            addr.sin_family=AF_INET;
            addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
            addr.sin_port=htons(9191);
            assert(connect(sock, (struct sockaddr *)&addr, sizeof(addr))==-1 && (errno==EACCES || errno==EPERM));
            close(sock);
        } else assert(errno==EACCES || errno==EPERM);
        assert(fork()==-1 && (errno==EACCES || errno==EPERM));
        _exit(0);
    }
    int status;
    assert(waitpid(pid,&status,0)==pid);
    unlink(name);
    assert(WIFEXITED(status) && WEXITSTATUS(status)==0);
    puts("PASS macOS offline profile denied scratch file read/write, outbound socket and process creation");
}
