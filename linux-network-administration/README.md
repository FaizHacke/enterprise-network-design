# Policy routing | reproduce an asymmetric return path

Run this one-shot Bash exercise in a disposable Linux VM with iproute2, procps, iputils-ping, grep and root namespace privileges. Review lab.sh before running `sudo bash lab.sh`. For an unprivileged review run `bash -n lab.sh && python3 check.py`.

```mermaid
graph LR
 A[Left • two sources] ---|10.0.0.0/30| R[Router]
 R ---|blue • 10.0.1.0/30| B[Right • 198.51.100.1]
 R ---|gold • 10.0.2.0/30| B
```

The router matches source 192.0.2.20/32 at priority 120. Table 120 sends the service route through gold. Other traffic follows main through blue. Replies for both sources return on blue. Loose reverse path filtering inside the two affected namespaces accommodates this asymmetry. The host settings remain unchanged.

| Stage | Source | Forward | Return |
|---|---|---|---|
| Baseline | .10 | blue | blue |
| Source rule | .20 | gold | blue |
| Service route removed from 120 | .20 | blue | blue |
| Route restored | .20 | gold | blue |

The critical distinction is between a lookup miss and a route whose next hop is dead. Only the former falls through here. Removing a route models withdrawal. It does not demonstrate automatic detection of link failure.

Each probe checks the router's forwarding lookup and end-to-end ICMP. The forwarding lookup uses peer-lan as its ingress interface. If the gold probe fails, compare the printed route, rp_filter state and right-side return route. The EXIT trap deletes only namespaces created successfully by this run. After an uncatchable interruption inspect `ip netns list` and remove only the three matching process-suffixed namespaces.
