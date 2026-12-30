FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
COPY install.sh /tmp/install.sh
RUN sh /tmp/install.sh --bin-dir /usr/local/bin && rm /tmp/install.sh
USER 65532:65532
WORKDIR /tmp
ENTRYPOINT ["/usr/local/bin/crimson"]
CMD ["--help"]
