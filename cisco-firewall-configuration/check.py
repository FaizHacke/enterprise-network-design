"""Evaluate the small inbound ACL subset used by this lab, in order."""
from ipaddress import ip_address, ip_network
from pathlib import Path
import csv
from collections import deque

lines = Path("asa.cfg").read_text().splitlines()
bindings = {}
rules = {}
for line in lines:
    if line.startswith("access-group "):
        _, acl, direction, _, interface = line.split()
        assert direction == "in"
        bindings[interface] = acl
    if line.startswith("access-list "):
        _, acl, kind, action, protocol, rest = line.split(maxsplit=5)
        assert kind == "extended" and protocol in ("tcp", "ip")
        rules.setdefault(acl, []).append((action, rest))
assert " nat (dmz,outside) static 192.0.2.10 service tcp 443 443" in lines


def address(tokens):
    first = tokens.popleft()
    if first == "any":
        return ip_network("0.0.0.0/0")
    if first == "host":
        return ip_network(tokens.popleft())
    return ip_network(first + "/" + tokens.popleft())


def verdict(zone, src, dst, port):
    if (zone, dst, port) == ("outside", "192.0.2.10", "443"):
        dst = "10.20.0.10"
    for action, rest in rules[bindings[zone]]:
        tokens = deque(rest.split())
        source, target = address(tokens), address(tokens)
        if tokens and tokens[-1] == "log":
            tokens.pop()
        if tokens and tokens[0] != "eq":
            raise ValueError(rest)
        if ip_address(src) in source and ip_address(dst) in target:
            if not tokens or list(tokens) == ["eq", port]:
                return {"permit": "ALLOW", "deny": "DROP"}[action]
    return "DROP"


with open("flows.csv", newline="") as file:
    for row in csv.DictReader(file):
        args = [row[k] for k in ("ingress", "source", "destination", "port")]
        print("packet-tracer input", args[0], "tcp", args[1], 49152, *args[2:], "detailed")
        assert verdict(*args) == row["expected"], row
