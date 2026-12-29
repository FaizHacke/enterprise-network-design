from pathlib import Path
import re

for vlan in (10, 20):
    values = []
    for n in (1, 2):
        cfg = Path(f"core{n}.cfg").read_text()
        def field(pattern):
            return int(re.search(pattern + r" (\d+)", cfg)[1])
        priority = field(f"standby {vlan} priority")
        penalty = field(f"standby {vlan} track 1 decrement")
        root = field(f"spanning-tree vlan {vlan} priority")
        assert f"standby {vlan} ip 10.10.{vlan}.1" in cfg
        assert "track 1 interface Gi0/2 line-protocol" in cfg
        assert f"standby {vlan} preempt" in cfg
        assert "switchport trunk allowed vlan 10,20" in cfg
        assert f"ip address 10.10.{vlan}.{n+1} 255.255.255.0" in cfg
        assert (priority == 110) == (n * 10 == vlan)
        values.append((priority, penalty, root))
    primary, backup = sorted(values, reverse=True)
    assert primary[0] > backup[0] > primary[0] - primary[1]
    assert primary[2] < backup[2]
    print("Aligned gateway and root, failover possible:", vlan)
