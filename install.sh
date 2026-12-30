#!/bin/sh
# Run as sh install.sh, or pipe into sh -s -- [--bin-dir /absolute/path].
set -eu
fail() { printf 'crimson: %s\n' "$*" >&2; exit 1; }

digest() {
    if command -v sha256sum >/dev/null 2>&1; then
        sum=$(sha256sum < "$1") || fail 'sha256sum failed'
    elif command -v shasum >/dev/null 2>&1; then
        sum=$(shasum -a 256 < "$1") || fail 'shasum failed'
    else
        fail 'need sha256sum or shasum'
    fi
    printf '%s\n' "${sum%% *}"
}

install_crimson() {
    version=0.4.5-preview
    case "$#:${1:-}" in
        0:) dir=${CRIMSON_BIN_DIR:-"${HOME:?HOME is unset}/.local/bin"} ;;
        2:--bin-dir) dir=$2 ;;
        1:--help) printf 'Usage: sh install.sh [--bin-dir /absolute/path]\n'; return ;;
        *) fail 'usage: sh install.sh [--bin-dir /absolute/path]' ;;
    esac
    case "$dir" in /*) ;; *) fail 'bin directory must be absolute' ;; esac

    # Only replace a recognized installation. The second hash is 0.4.4-preview.
    case "$(uname -s)-$(uname -m)" in
        Darwin-arm64)
            arch=darwin-arm64
            pin=d79beedb1765f84c8084b6ccec413d11a6a880ae47d938118371bf17b646976b
            old=d934aa0971f217c15431d59a3e52e65f63a082f44ef7e04ed4fa0d528dd53725 ;;
        Linux-x86_64|Linux-amd64)
            arch=linux-x64
            pin=b2a0e1ae7571f3cc9143fc80c8606aa766f24e06e007af22decdbb623044b517
            old=0f31c1f7c11b79851d6a34b472322ae81ae69cc351e5063111eaae0c336c8a31 ;;
        Linux-aarch64|Linux-arm64)
            arch=linux-arm64
            pin=0adfdf2d1b1ef2e4477ec9ec08c813727456757e937759409ed136e84070f1af
            old=afbef237aacbe7d20b29601c7738a4d9bf069ab17f390d6fd9124845bf7059c2 ;;
        *) fail 'supported platforms are macOS arm64, Linux x64 and Linux arm64' ;;
    esac
    url="https://github.com/nyfeblade/crimson-agent/releases/download/v$version/crimson-$arch"
    umask 077
    mkdir -p "$dir"
    cd -P "$dir"
    tmp=$(mktemp ./.crimson.XXXXXXXX)
    trap 'rm "$tmp"' 0
    trap 'exit 1' HUP INT TERM
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --connect-timeout 10 --max-time 180 --output "$tmp" "$url" </dev/null
    [ "$(digest "$tmp")" = "$pin" ] || fail 'binary SHA-256 mismatch'
    chmod 755 "$tmp"
    [ ! -L ./crimson ] || fail "refusing to replace symlink $dir/crimson"
    if [ -e ./crimson ]; then
        [ -f ./crimson ] || fail "refusing to replace $dir/crimson"
        case "$(digest ./crimson)" in
            "$pin"|"$old") mv "$tmp" ./crimson; trap - 0 ;;
            *) fail "unrecognized $dir/crimson, choose another --bin-dir" ;;
        esac
    else
        # Publish a new name only if it is still free.
        ln "$tmp" ./crimson
    fi
    printf 'Installed Crimson %s at %s/crimson\n' "$version" "$dir"
    printf '%s\n' 'Pre-alpha. Blood and its TLS implementation are unaudited. Use isolated, trusted inputs.' >&2
}

# Keep all installation steps inside the function so a truncated pipe fails closed.
install_crimson "$@"
