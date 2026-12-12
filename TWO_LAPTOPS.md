# Athena 2 | Two-laptop demo

1. Connect both laptops to the same trusted private Wi-Fi or phone hotspot. Use a network that allows devices to reach one another.
2. Laptop 1 needs Python 3.11 and Node.js 22.12+ with npm. Double-click START_TWO_LAPTOPS.bat. First-time dependency installation requires internet. No Docker is needed. Keep the window open.
3. The SOC opens at http://127.0.0.1:8787/soc on laptop 1. On laptop 2 open the printed Controller URL with laptop 1's Wi-Fi IPv4 address. If unsure, compare with ipconfig. Keep the random suffix intact. The 127.0.0.1 controller link is for testing on laptop 1 only. Laptop 2 only needs a browser, even if you cloned the project there.
4. Click Benign session, Brute-force, Credential spray, then DDoS replay. Match the ID on the controller with the SOC banner. Expect one safe session followed by two flagged sessions and a six-source burst. The burst models distributed login failures, not service downtime. The displayed source IPs and timestamps are synthetic.
5. If the page won't load, check the Wi-Fi address, private-network firewall permission for Python on TCP 8787 and hotspot client isolation. Use the local controller link as a fallback. Never forward this port to the internet. The link travels over HTTP and anyone with it on the network can trigger demo events.
6. Ctrl+C stops the server. Restart for an empty dashboard and a fresh link. The dashboard retains 60 sessions and 120 recent events, with a cumulative event count. The demo uses Athena's real aggregation, rules and Isolation Forest on synthetic Cowrie records. No live SSH, Elasticsearch or Kibana writes occur. The original single-laptop checkout remains independent.

After building the dashboard, run python verify_paired.py with Chrome installed for a local two-page smoke test.
