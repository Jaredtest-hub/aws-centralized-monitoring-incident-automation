#!/bin/bash
set -euo pipefail

dnf install -y nginx

cat > /usr/share/nginx/html/index.html <<'HTML'
<!DOCTYPE html>
<html>
<head>
    <title>AWS Monitoring Lab</title>
</head>
<body>
    <h1>AWS Centralized Monitoring Project</h1>
    <p>Nginx test workload is running successfully.</p>
    <p>Project: jared-monitoring-2026</p>
</body>
</html>
HTML

systemctl enable nginx
systemctl restart nginx

systemctl is-active nginx
