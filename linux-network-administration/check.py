"""Offline assertions about lab isolation and intended probe order."""
from pathlib import Path
import re
script = Path('lab.sh').read_text()
for line in script.splitlines():
    if line.strip().startswith('ip '):
        assert line.strip().startswith(('ip -n ', 'ip netns ')), line
assert 'trap cleanup EXIT' in script
assert 'from 192.0.2.20/32 lookup 120' in script
assert re.findall(r'^probe 192.0.2.(\d+) (\w+)$', script, re.M) == [
    ('10', 'blue'), ('20', 'gold'), ('20', 'blue'), ('20', 'gold')]
print('Namespace scoping and four probe stages checked')
