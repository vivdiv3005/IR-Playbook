# 📋 Incident Response Playbook

Interactive IR playbook with step-by-step checklists, owner assignment, sign-off tracking, and Gantt timeline. Built with Streamlit + Plotly.

## Features

- **6 full playbooks** — Ransomware, Data Exfiltration, Phishing/BEC, Insider Threat, DDoS, Vulnerability Exploit
- **Multi-incident support** — open and switch between multiple active incidents simultaneously
- **Interactive checklist** — checkbox each step, assign owners, capture sign-off names, add notes
- **SLA tracking** — each step has a target time; overdue steps highlighted in red
- **Phase progress bars** — see which phase is bottlenecked at a glance
- **Dashboard tab** — phase completion chart, step status donut, owner assignment table
- **Gantt timeline** — planned SLA schedule vs actual completion, with "Now" marker
- **Export** — download full incident report as .txt or .json

## Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/ir-playbook.git
cd ir-playbook
pip install -r requirements.txt
streamlit run app.py
```

## Playbooks

| Playbook | Severity | Phases | Steps | SLA |
|----------|----------|--------|-------|-----|
| 🔒 Ransomware | CRITICAL | 6 | 25 | 4hr |
| 📤 Data Exfiltration | CRITICAL | 5 | 20 | 4hr |
| 🎣 Phishing / BEC | HIGH | 5 | 19 | 8hr |
| 👤 Insider Threat | HIGH | 5 | 18 | 24hr |
| 🌊 DDoS | HIGH | 4 | 14 | 2hr |
| 💥 Vulnerability Exploit | CRITICAL | 4 | 15 | 4hr |

## SOC Dashboard Series (complete)
- ✅ SOC SLA Dashboard
- ✅ Threat Intelligence Map
- ✅ Insider Threat Scorer
- ✅ MTTR / MTTD Tracker
- ✅ CVE Vulnerability Scanner
- ✅ Log Anomaly Detector
- ✅ IR Playbook ← this app

## License
MIT
