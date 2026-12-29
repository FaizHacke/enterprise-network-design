# Three-zone Cisco ASA | test NAT and ACL order

Use a clean routed ASA 9.x lab with three matching interfaces. Adjust interface IDs in asa.cfg for your image. Paste in configuration mode using the simulator console. The fixture assumes no prior NAT or access groups.

| Zone | Address | What can start a session |
|---|---|---|
| Outside | 192.0.2.2/24 | HTTPS to 192.0.2.10 translated to 10.20.0.10 |
| Inside | 10.10.0.1/24 | HTTPS to the DMZ portal and external destinations |
| DMZ | 10.20.0.1/24 | No new outbound sessions |

The WAN router at 192.0.2.1 leads to the test client 198.51.100.8. The portal uses 10.20.0.1 as its gateway. Inside clients use 10.10.0.1. Use the portal's private address internally. The inbound outside ACL matches the real server address after static service translation. Established replies rely on state tracking.

## Verify eight flows

Run `python3 check.py` to compare the modeled ACL decisions with flows.csv and print ASA packet-tracer commands. Run the printed lines individually on the ASA and compare each final Action field in CSV order. Inspect `show nat detail`, `show access-list` and, after real test traffic, `show conn` and `show xlate`.

## Regression exercise

In a scratch file move the STAFF_IN general HTTPS permit before the DMZ subnet deny. Rerun the checker. The .11 negative case should now fail. Restore the original order and confirm all eight cases pass. If a live test differs, inspect the UN-NAT and ACCESS-LIST phases separately, then verify the next hop.

The Python model recognizes only the sample's address, TCP port and static translation forms. It cannot simulate ASA routing, state, proxy ARP or NAT precedence. Restore a clean simulator snapshot after the lab.
