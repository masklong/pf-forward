#!/bin/bash
echo "=== PF Status ==="
sudo pfctl -s info | grep -i status

echo -e "\n=== Anchor File ==="
if [ -f /etc/pf.anchors/redirect80to8090 ]; then
    cat /etc/pf.anchors/redirect80to8090
else
    echo "Anchor file does NOT exist"
fi

echo -e "\n=== PF.conf Anchor Config ==="
grep -A1 redirect80to8090 /etc/pf.conf || echo "No anchor config in pf.conf"

echo -e "\n=== Loaded NAT Rules (Anchor) ==="
sudo pfctl -s nat -a redirect80to8090 || echo "No rules in anchor"

echo -e "\n=== All NAT Rules ==="
sudo pfctl -s nat

echo -e "\n=== Port 8090 Status ==="
lsof -i :8090 | head -3

echo -e "\n=== Port 80 Status ==="
lsof -i :80 | head -3
