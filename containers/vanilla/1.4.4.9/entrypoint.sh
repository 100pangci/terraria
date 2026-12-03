#!/bin/bash

cd /vanilla || exit 1

pipe_dir=$(mktemp -d) || exit 1
pipe="$pipe_dir/console"
console_pid=
stop_requested=false

cleanup() {
    if [ -n "$console_pid" ]; then
        kill "$console_pid" 2>/dev/null || true
        wait "$console_pid" 2>/dev/null || true
    fi
    rm -f -- "$pipe"
    rmdir -- "$pipe_dir"
}

stop_server() {
    trap '' SIGTERM SIGINT
    if [ -n "$console_pid" ]; then
        kill "$console_pid" 2>/dev/null || true
    fi

    echo "[Entrypoint] Sending 'exit' to Terraria Server..."
    if ! timeout --signal=KILL 1s bash -c 'printf "%s\n" exit >&4'; then
        kill -TERM "$server_pid" 2>/dev/null || true
    fi
    wait "$server_pid"
    exit $?
}

trap cleanup EXIT
trap 'stop_requested=true' SIGTERM SIGINT
mkfifo "$pipe" || exit 1

# Keep the FIFO open independently of attach stdin so a disconnect cannot
# send EOF to the server or leave shutdown waiting for a reader to open it.
exec 4<>"$pipe" || exit 1
./run.sh "$@" <"$pipe" 4>&- &
server_pid=$!

# Save the container's stdin before Bash redirects an async command to /dev/null.
exec 3<&0 || exit 1
(
    seen_input=false
    while IFS= read -r line; do
        if [ -n "$line" ]; then
            seen_input=true
        elif ! $seen_input; then
            continue
        fi
        printf '%s\n' "$line" >&4 || break
    done
) <&3 &
console_pid=$!
exec 3<&-

trap stop_server SIGTERM SIGINT
if $stop_requested; then
    stop_server
fi
wait "$server_pid"
