# Mini Uptime Monitor & Alert Bot

A lightweight, serverless uptime monitoring bot built with Python and GitHub Actions. It periodically checks target URLs for availability, response latency, and SSL certificate expiration, then sends state-change alerts via Discord or Telegram webhooks.

**Live Status Dashboard:** https://naufal-luthfandaffa.github.io/uptime-monitor-bot/

## Features
- **HTTP/HTTPS Health Checks:** Tracks status codes and response latency.
- **SSL Expiry Monitoring:** Alerts before SSL certificates expire.
- **State-Change Alerts:** Only notifies when a site goes down, recovers, or hits an SSL warning (tracked in `data/state.json`).
- **Automated Scheduling:** Runs on a cron schedule using GitHub Actions.
- **Discord & Telegram Support:** Sends alerts via webhook/bot API.
- **Live Status Page:** Auto-updated web dashboard hosted on GitHub Pages (`docs/index.html`).

## Project Structure
```text
uptime-monitor-bot/
├── .github/workflows/
│   └── monitor.yml       # Scheduled GitHub Actions workflow
├── config/
│   └── targets.json      # List of URLs to monitor
├── data/
│   └── state.json        # Saved state from the latest run
├── docs/
│   └── index.html        # GitHub Pages status dashboard
├── src/
│   ├── checker.py        # HTTP & SSL check logic
│   ├── notifier.py       # Discord & Telegram alert handlers
│   └── main.py           # Entrypoint orchestrating checks & alerts
└── requirements.txt
