#!/usr/bin/env bash
set -euo pipefail
# All links are created in new namespaces. Never change the host routing table.
a=left-$$
r=router-$$
b=right-$$
owned=()
cleanup() {
    for ns in "${owned[@]}"; do ip netns del "$ns" || true; done
}
trap cleanup EXIT
trap 'exit 130' INT TERM
for ns in "$a" "$r" "$b"; do
    ip netns add "$ns"
    owned+=("$ns")
    ip -n "$ns" link set lo up
done
pair() {
    local first=$1 second=$2 name=$3 prefix=$4
    ip -n "$first" link add "$name" type veth peer name "peer-$name"
    ip -n "$first" link set "peer-$name" netns "$second"
    ip -n "$first" addr add "$prefix.1/30" dev "$name"
    ip -n "$second" addr add "$prefix.2/30" dev "peer-$name"
    ip -n "$first" link set "$name" up
    ip -n "$second" link set "peer-$name" up
}
pair "$a" "$r" lan 10.0.0
pair "$r" "$b" blue 10.0.1
pair "$r" "$b" gold 10.0.2
ip netns exec "$r" sysctl -qw net.ipv4.ip_forward=1
for ns in "$r" "$b"; do
    ip netns exec "$ns" sh -ec 'for f in /proc/sys/net/ipv4/conf/*/rp_filter; do echo 2 > "$f"; done'
done
ip -n "$a" addr add 192.0.2.10/32 dev lo
ip -n "$a" addr add 192.0.2.20/32 dev lo
ip -n "$a" route add default via 10.0.0.2
ip -n "$b" addr add 198.51.100.1/32 dev lo
ip -n "$b" route add 192.0.2.0/24 via 10.0.1.1
ip -n "$r" route add 192.0.2.0/24 via 10.0.0.1
ip -n "$r" route add 198.51.100.1/32 via 10.0.1.2
ip -n "$r" route add table 120 10.0.2.0/30 dev gold scope link
ip -n "$r" route add table 120 198.51.100.1/32 via 10.0.2.2 dev gold
ip -n "$r" rule add priority 120 from 192.0.2.20/32 lookup 120
probe() {
    local src=$1 expected=$2 route
    route=$(ip -n "$r" route get 198.51.100.1 from "$src" iif peer-lan)
    echo "$route"
    grep -qw "$expected" <<< "$route"
    ip netns exec "$a" ping -I "$src" -c 2 -W 2 198.51.100.1
}
probe 192.0.2.10 blue
probe 192.0.2.20 gold
ip -n "$r" route del table 120 198.51.100.1/32
probe 192.0.2.20 blue
ip -n "$r" route add table 120 198.51.100.1/32 via 10.0.2.2 dev gold
probe 192.0.2.20 gold
ip -n "$r" -s link show gold
