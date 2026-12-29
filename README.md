# Dual-core campus | first-hop resilience

Build an isolated IOSvL2 campus with two multilayer switches, one access switch and one IOSv WAN router. Start with empty configurations. Paste the matching .cfg files in global configuration mode. Adjust port names for your image.

```mermaid
graph TD
 W[WAN • Lo0 10.255.0.1] ---|Gi0/0| A[Core 1]
 W ---|Gi0/1| B[Core 2]
 A ---|Gi0/0 trunk| B
 A ---|Gi0/1| S[Access]
 B ---|Gi0/1 to access Gi0/2| S
```

Each core uses Gi0/2 toward WAN. Attach 10.10.10.50/24 to access Gi0/3 and 10.10.20.50/24 to Gi1/0. Gateways end in .1. VLAN 20 represents an endpoint segment without phone signaling.

| VLAN | STP root and preferred gateway | Standby | WAN prefix |
|---|---|---|---|
| 10 | Core 1 | Core 2 | 10.0.1.0/30 on Core 1 |
| 20 | Core 2 | Core 1 | 10.0.2.0/30 on Core 2 |

## Failure drill

1. Capture `show standby brief`, `show spanning-tree vlan 10` and `show ip ospf neighbor`. Each core should have a FULL WAN adjacency. WAN may use both cores for return traffic.
2. From both hosts continuously ping 10.255.0.1. Shut Gi0/2 on Core 1 only. Its priority falls from 110 to 80. Core 2 should own both gateways after convergence. Record loss and compare the STP root, which stays on Core 1 for VLAN 10.
3. Restore with `no shutdown`. Verify preemption and both return paths. Repeat with the access switch Gi0/1 disconnected to isolate STP recovery from WAN tracking.
4. A remote failure with line protocol still up will escape this tracker. Compare the OSPF table with HSRP state before attributing a black hole to STP.

Run `python3 check.py` for static priority, gateway identity, preemption, trunk and uplink tracking checks. Timers, actual packet loss and IOS feature support require simulation.

## Independent labs

Run each exercise from its own directory with its own topology.

- [Linux source-based routing and asymmetric paths](linux-network-administration/)
- [Cisco ASA three-zone firewall and NAT](cisco-firewall-configuration/)

## Recheck all three labs from the repository root

```sh
python3 check.py
(cd linux-network-administration && bash -n lab.sh && python3 check.py)
(cd cisco-firewall-configuration && python3 check.py)
```

The Linux check inspects script text without changing the network. The ASA checker evaluates a limited ACL model and prints simulator commands. Keep live observations separate from these offline results.
