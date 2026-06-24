"""All incident response playbooks — data only, no Streamlit imports."""

TEAM_ROLES = [
    "SOC Tier 1", "SOC Tier 2", "IR Lead", "CISO", "Legal / DPO",
    "IT Operations", "Cloud Security", "Endpoint Security",
    "HR", "Communications", "Executive", "Vendor / MSSP"
]

PLAYBOOKS = {
    "ransomware": {
        "name": "Ransomware",
        "icon": "🔒",
        "severity": "CRITICAL",
        "description": "Active ransomware encryption or post-encryption recovery. Treat as P1 — every minute costs data.",
        "sla_resolve_hr": 4,
        "phases": [
            {
                "name": "Detection & Triage",
                "color": "#E24B4A",
                "steps": [
                    {"id":"r01","task":"Confirm ransomware activity via EDR / SIEM alert","owner":"SOC Tier 1","sla_min":5,"critical":True,"notes":"Check for mass file rename events (.locked, .encrypted extensions)"},
                    {"id":"r02","task":"Identify affected hosts and blast radius","owner":"SOC Tier 2","sla_min":15,"critical":True,"notes":"Query EDR for lateral movement indicators from patient zero"},
                    {"id":"r03","task":"Classify ransomware family if possible","owner":"SOC Tier 2","sla_min":20,"critical":False,"notes":"Check ransom note, extension, and ID Ransomware (https://id-ransomware.malwarehunterteam.com)"},
                    {"id":"r04","task":"Alert IR Lead and CISO immediately","owner":"SOC Tier 1","sla_min":10,"critical":True,"notes":"Do not wait for full analysis — escalate now"},
                ]
            },
            {
                "name": "Containment",
                "color": "#EF9F27",
                "steps": [
                    {"id":"r05","task":"Isolate affected endpoints from network","owner":"IR Lead","sla_min":30,"critical":True,"notes":"Use EDR kill-switch or manually disable NIC — do NOT power off (preserves memory forensics)"},
                    {"id":"r06","task":"Disable compromised service accounts","owner":"IT Operations","sla_min":30,"critical":True,"notes":"Especially any accounts seen in lateral movement path"},
                    {"id":"r07","task":"Snapshot all affected VMs before further action","owner":"Cloud Security","sla_min":45,"critical":True,"notes":"Critical for forensics and potential decryption key recovery"},
                    {"id":"r08","task":"Block C2 domains/IPs at firewall and DNS","owner":"IT Operations","sla_min":30,"critical":True,"notes":"Extract IOCs from ransom note and EDR telemetry"},
                    {"id":"r09","task":"Preserve memory dumps from live systems","owner":"IR Lead","sla_min":60,"critical":False,"notes":"Some ransomware keeps encryption keys in memory briefly"},
                ]
            },
            {
                "name": "Eradication",
                "color": "#378ADD",
                "steps": [
                    {"id":"r10","task":"Identify and close initial access vector","owner":"IR Lead","sla_min":120,"critical":True,"notes":"RDP, phishing, vulnerable service — patch or disable before recovery"},
                    {"id":"r11","task":"Scan all systems for ransomware payload","owner":"Endpoint Security","sla_min":120,"critical":True,"notes":"Use offline scanner to avoid re-infection"},
                    {"id":"r12","task":"Reset all privileged credentials","owner":"IT Operations","sla_min":90,"critical":True,"notes":"Assume all credentials in scope are compromised"},
                    {"id":"r13","task":"Verify no persistence mechanisms remain","owner":"IR Lead","sla_min":180,"critical":True,"notes":"Check scheduled tasks, registry run keys, startup folders"},
                ]
            },
            {
                "name": "Recovery",
                "color": "#639922",
                "steps": [
                    {"id":"r14","task":"Restore from last known-good backup","owner":"IT Operations","sla_min":240,"critical":True,"notes":"Verify backup integrity BEFORE restore — check for backup encryption"},
                    {"id":"r15","task":"Rebuild affected systems from golden image where backups unavailable","owner":"IT Operations","sla_min":480,"critical":False,"notes":""},
                    {"id":"r16","task":"Validate restored systems before reconnecting to network","owner":"IR Lead","sla_min":300,"critical":True,"notes":"Run full AV scan and check for persistence post-restore"},
                    {"id":"r17","task":"Monitor for re-infection for 72 hours post-recovery","owner":"SOC Tier 2","sla_min":4320,"critical":True,"notes":""},
                ]
            },
            {
                "name": "Legal & Comms",
                "color": "#7F77DD",
                "steps": [
                    {"id":"r18","task":"Assess regulatory notification obligations (GDPR 72hr, etc.)","owner":"Legal / DPO","sla_min":120,"critical":True,"notes":"Notify DPO immediately if PII may be exfiltrated"},
                    {"id":"r19","task":"Do NOT pay ransom without legal and executive sign-off","owner":"Executive","sla_min":60,"critical":True,"notes":"Paying does not guarantee decryption and may violate sanctions"},
                    {"id":"r20","task":"Prepare customer/partner communications if data confirmed exfiltrated","owner":"Communications","sla_min":480,"critical":False,"notes":""},
                    {"id":"r21","task":"File police report / FBI IC3 report","owner":"Legal / DPO","sla_min":1440,"critical":False,"notes":"Required in many jurisdictions; may assist with insurance claim"},
                ]
            },
            {
                "name": "Post-Incident",
                "color": "#555",
                "steps": [
                    {"id":"r22","task":"Complete full root cause analysis (RCA)","owner":"IR Lead","sla_min":4320,"critical":True,"notes":""},
                    {"id":"r23","task":"Document timeline and lessons learned","owner":"SOC Tier 2","sla_min":4320,"critical":False,"notes":""},
                    {"id":"r24","task":"Update detection rules based on IOCs","owner":"SOC Tier 2","sla_min":1440,"critical":True,"notes":""},
                    {"id":"r25","task":"Present findings to executive team","owner":"CISO","sla_min":10080,"critical":False,"notes":""},
                ]
            },
        ]
    },
    "data_exfil": {
        "name": "Data Exfiltration",
        "icon": "📤",
        "severity": "CRITICAL",
        "description": "Confirmed or suspected unauthorised data transfer to external destination. Activate GDPR 72-hour clock.",
        "sla_resolve_hr": 4,
        "phases": [
            {
                "name": "Detection & Triage",
                "color": "#E24B4A",
                "steps": [
                    {"id":"e01","task":"Confirm exfiltration via DLP / SIEM / network logs","owner":"SOC Tier 1","sla_min":10,"critical":True,"notes":"Check for large outbound transfers, DNS tunnelling, or cloud upload events"},
                    {"id":"e02","task":"Identify source account and endpoint","owner":"SOC Tier 2","sla_min":15,"critical":True,"notes":""},
                    {"id":"e03","task":"Estimate volume and classification of data exfiltrated","owner":"IR Lead","sla_min":30,"critical":True,"notes":"PII, PCI, IP, credentials — classification determines notification path"},
                    {"id":"e04","task":"Notify CISO and Legal / DPO immediately","owner":"SOC Tier 1","sla_min":15,"critical":True,"notes":"Start GDPR 72-hour clock if PII involved"},
                ]
            },
            {
                "name": "Containment",
                "color": "#EF9F27",
                "steps": [
                    {"id":"e05","task":"Block destination IP/domain at firewall","owner":"IT Operations","sla_min":20,"critical":True,"notes":""},
                    {"id":"e06","task":"Revoke session tokens and reset credentials of compromised account","owner":"IT Operations","sla_min":20,"critical":True,"notes":""},
                    {"id":"e07","task":"Isolate source endpoint","owner":"Endpoint Security","sla_min":30,"critical":True,"notes":""},
                    {"id":"e08","task":"Preserve network PCAP and proxy logs","owner":"IR Lead","sla_min":60,"critical":True,"notes":"Critical for legal proceedings — do not overwrite"},
                ]
            },
            {
                "name": "Investigation",
                "color": "#378ADD",
                "steps": [
                    {"id":"e09","task":"Determine exfiltration method (email, cloud, DNS, USB)","owner":"IR Lead","sla_min":120,"critical":True,"notes":""},
                    {"id":"e10","task":"Identify full scope — what data, over what period","owner":"SOC Tier 2","sla_min":180,"critical":True,"notes":"Review DLP, email gateway, and proxy logs for last 90 days"},
                    {"id":"e11","task":"Determine if exfiltration is ongoing or historical","owner":"IR Lead","sla_min":60,"critical":True,"notes":""},
                    {"id":"e12","task":"Preserve evidence chain of custody","owner":"IR Lead","sla_min":120,"critical":True,"notes":"Hash all evidence files; document who accessed what"},
                ]
            },
            {
                "name": "Legal & Notification",
                "color": "#7F77DD",
                "steps": [
                    {"id":"e13","task":"Conduct formal data breach assessment","owner":"Legal / DPO","sla_min":240,"critical":True,"notes":""},
                    {"id":"e14","task":"File regulator notification (GDPR Article 33 — 72 hours)","owner":"Legal / DPO","sla_min":4320,"critical":True,"notes":"Clock starts from when organisation becomes aware"},
                    {"id":"e15","task":"Notify affected data subjects if required (Article 34)","owner":"Legal / DPO","sla_min":10080,"critical":False,"notes":"Only if high risk to individuals"},
                    {"id":"e16","task":"Notify cyber insurance carrier","owner":"Legal / DPO","sla_min":1440,"critical":False,"notes":""},
                    {"id":"e17","task":"Engage external legal counsel if litigation risk","owner":"Executive","sla_min":2880,"critical":False,"notes":""},
                ]
            },
            {
                "name": "Post-Incident",
                "color": "#555",
                "steps": [
                    {"id":"e18","task":"Implement DLP rule improvements","owner":"SOC Tier 2","sla_min":10080,"critical":True,"notes":""},
                    {"id":"e19","task":"Review and tighten data access controls","owner":"IT Operations","sla_min":10080,"critical":True,"notes":""},
                    {"id":"e20","task":"Complete RCA and lessons-learned report","owner":"IR Lead","sla_min":4320,"critical":False,"notes":""},
                ]
            },
        ]
    },
    "phishing": {
        "name": "Phishing / BEC",
        "icon": "🎣",
        "severity": "HIGH",
        "description": "Phishing email campaign or Business Email Compromise. May lead to credential theft, wire fraud, or malware.",
        "sla_resolve_hr": 8,
        "phases": [
            {
                "name": "Detection & Triage",
                "color": "#E24B4A",
                "steps": [
                    {"id":"p01","task":"Obtain original email with headers from reporter","owner":"SOC Tier 1","sla_min":15,"critical":True,"notes":"Ask user NOT to click — forward as attachment"},
                    {"id":"p02","task":"Analyse email headers, links, and attachments in sandbox","owner":"SOC Tier 2","sla_min":30,"critical":True,"notes":"Use ANY.RUN, VirusTotal, or internal sandbox"},
                    {"id":"p03","task":"Determine if credentials were entered on phishing page","owner":"SOC Tier 1","sla_min":20,"critical":True,"notes":"Check proxy logs for visits to phishing domain"},
                    {"id":"p04","task":"Search for other recipients of same campaign","owner":"SOC Tier 2","sla_min":30,"critical":True,"notes":"Query email gateway for same sender, subject, or attachment hash"},
                ]
            },
            {
                "name": "Containment",
                "color": "#EF9F27",
                "steps": [
                    {"id":"p05","task":"Block phishing domain/sender at email gateway","owner":"IT Operations","sla_min":20,"critical":True,"notes":""},
                    {"id":"p06","task":"Delete/quarantine phishing emails from all mailboxes","owner":"IT Operations","sla_min":30,"critical":True,"notes":"Use admin purge in M365/Google Workspace"},
                    {"id":"p07","task":"Reset credentials for any users who clicked","owner":"IT Operations","sla_min":30,"critical":True,"notes":"Force MFA re-enrolment if applicable"},
                    {"id":"p08","task":"Revoke active sessions for affected accounts","owner":"IT Operations","sla_min":20,"critical":True,"notes":""},
                    {"id":"p09","task":"Check for mail forwarding rules added by attacker","owner":"SOC Tier 2","sla_min":45,"critical":True,"notes":"Classic BEC tactic — check all inbox rules on affected accounts"},
                ]
            },
            {
                "name": "Investigation",
                "color": "#378ADD",
                "steps": [
                    {"id":"p10","task":"Check for MFA bypass or token theft","owner":"IR Lead","sla_min":60,"critical":True,"notes":"Look for Adversary-in-the-Middle (AiTM) indicators"},
                    {"id":"p11","task":"Review affected account activity for past 30 days","owner":"SOC Tier 2","sla_min":90,"critical":True,"notes":"Focus on email reads, file access, financial transactions"},
                    {"id":"p12","task":"Determine if BEC wire transfer fraud occurred","owner":"Legal / DPO","sla_min":60,"critical":True,"notes":"Contact finance team immediately — wire transfers may be reversible within 72 hours"},
                    {"id":"p13","task":"Submit phishing URL to Google Safe Browsing and Microsoft","owner":"SOC Tier 1","sla_min":60,"critical":False,"notes":"Protects other organisations"},
                ]
            },
            {
                "name": "Recovery & Comms",
                "color": "#639922",
                "steps": [
                    {"id":"p14","task":"Notify all employees of active campaign","owner":"Communications","sla_min":60,"critical":True,"notes":""},
                    {"id":"p15","task":"Contact bank if fraudulent wire transfer suspected","owner":"Executive","sla_min":30,"critical":True,"notes":"Time-critical — contact within 24 hours for best chance of recall"},
                    {"id":"p16","task":"Conduct targeted phishing awareness training for affected users","owner":"HR","sla_min":10080,"critical":False,"notes":""},
                ]
            },
            {
                "name": "Post-Incident",
                "color": "#555",
                "steps": [
                    {"id":"p17","task":"Update email gateway rules and DMARC/DKIM/SPF","owner":"IT Operations","sla_min":1440,"critical":True,"notes":""},
                    {"id":"p18","task":"Complete RCA","owner":"IR Lead","sla_min":4320,"critical":False,"notes":""},
                    {"id":"p19","task":"Add IOCs to threat intel platform","owner":"SOC Tier 2","sla_min":1440,"critical":False,"notes":""},
                ]
            },
        ]
    },
    "insider_threat": {
        "name": "Insider Threat",
        "icon": "👤",
        "severity": "HIGH",
        "description": "Malicious or negligent insider activity. Requires careful HR and legal coordination — handle with discretion.",
        "sla_resolve_hr": 24,
        "phases": [
            {
                "name": "Detection & Triage",
                "color": "#E24B4A",
                "steps": [
                    {"id":"i01","task":"Validate alert — rule out false positive","owner":"SOC Tier 2","sla_min":30,"critical":True,"notes":"Insider threat alerts have high FP rate — verify with at least 2 independent signals"},
                    {"id":"i02","task":"Brief CISO and HR confidentially — limit to need-to-know","owner":"IR Lead","sla_min":60,"critical":True,"notes":"Do NOT alert the subject or their direct manager at this stage"},
                    {"id":"i03","task":"Engage Legal before any investigation steps","owner":"Legal / DPO","sla_min":60,"critical":True,"notes":"Employment law varies by jurisdiction — legal must greenlight investigative steps"},
                ]
            },
            {
                "name": "Covert Evidence Collection",
                "color": "#EF9F27",
                "steps": [
                    {"id":"i04","task":"Enable enhanced audit logging on subject account","owner":"SOC Tier 2","sla_min":120,"critical":True,"notes":"Do covertly — do not alert subject"},
                    {"id":"i05","task":"Collect and preserve all relevant logs (90-day lookback)","owner":"IR Lead","sla_min":180,"critical":True,"notes":"Email, DLP, badge access, VPN, print logs"},
                    {"id":"i06","task":"Review data access and download patterns","owner":"SOC Tier 2","sla_min":240,"critical":True,"notes":""},
                    {"id":"i07","task":"Identify externalisation vectors (USB, personal email, cloud)","owner":"SOC Tier 2","sla_min":240,"critical":True,"notes":""},
                    {"id":"i08","task":"Maintain chain of custody on all evidence","owner":"IR Lead","sla_min":120,"critical":True,"notes":"Critical for legal proceedings"},
                ]
            },
            {
                "name": "HR & Legal Action",
                "color": "#378ADD",
                "steps": [
                    {"id":"i09","task":"Present evidence dossier to Legal and HR","owner":"IR Lead","sla_min":2880,"critical":True,"notes":""},
                    {"id":"i10","task":"Determine action: terminate, suspend, monitor, or refer to police","owner":"Executive","sla_min":2880,"critical":True,"notes":""},
                    {"id":"i11","task":"Prepare account suspension procedure (execute on instruction)","owner":"IT Operations","sla_min":120,"critical":True,"notes":"Revoke all access simultaneously across all systems"},
                    {"id":"i12","task":"Secure physical assets (laptop, badge, tokens)","owner":"HR","sla_min":60,"critical":True,"notes":"Coordinate with facilities for badge deactivation"},
                ]
            },
            {
                "name": "Remediation",
                "color": "#639922",
                "steps": [
                    {"id":"i13","task":"Assess and remediate any backdoors or persistence","owner":"Endpoint Security","sla_min":480,"critical":True,"notes":""},
                    {"id":"i14","task":"Audit and remove any excessive access subject granted others","owner":"IT Operations","sla_min":480,"critical":False,"notes":""},
                    {"id":"i15","task":"Notify data subjects if PII was compromised","owner":"Legal / DPO","sla_min":4320,"critical":False,"notes":""},
                ]
            },
            {
                "name": "Post-Incident",
                "color": "#555",
                "steps": [
                    {"id":"i16","task":"Review and tighten insider threat monitoring programme","owner":"CISO","sla_min":10080,"critical":True,"notes":""},
                    {"id":"i17","task":"Conduct privileged access review for all similar-role users","owner":"IT Operations","sla_min":10080,"critical":False,"notes":""},
                    {"id":"i18","task":"Complete RCA — how was access level possible?","owner":"IR Lead","sla_min":4320,"critical":False,"notes":""},
                ]
            },
        ]
    },
    "ddos": {
        "name": "DDoS Attack",
        "icon": "🌊",
        "severity": "HIGH",
        "description": "Volumetric, protocol, or application-layer DDoS attack impacting service availability.",
        "sla_resolve_hr": 2,
        "phases": [
            {
                "name": "Detection & Triage",
                "color": "#E24B4A",
                "steps": [
                    {"id":"d01","task":"Confirm DDoS via traffic analysis — rule out self-inflicted outage","owner":"SOC Tier 1","sla_min":10,"critical":True,"notes":"Check for traffic spike pattern vs normal baseline"},
                    {"id":"d02","task":"Classify attack type: volumetric, protocol, or application layer","owner":"SOC Tier 2","sla_min":15,"critical":True,"notes":"Determines mitigation approach"},
                    {"id":"d03","task":"Notify IT Operations and cloud/CDN provider","owner":"SOC Tier 1","sla_min":10,"critical":True,"notes":""},
                ]
            },
            {
                "name": "Mitigation",
                "color": "#EF9F27",
                "steps": [
                    {"id":"d04","task":"Enable DDoS protection (Cloudflare, AWS Shield, Akamai)","owner":"Cloud Security","sla_min":15,"critical":True,"notes":""},
                    {"id":"d05","task":"Implement upstream rate limiting and geo-blocking","owner":"IT Operations","sla_min":20,"critical":True,"notes":""},
                    {"id":"d06","task":"Activate traffic scrubbing / blackhole routing for attack IPs","owner":"IT Operations","sla_min":20,"critical":True,"notes":"Contact upstream ISP for BGP blackholing if needed"},
                    {"id":"d07","task":"Scale up backend capacity if application-layer attack","owner":"Cloud Security","sla_min":30,"critical":False,"notes":"Auto-scaling may help absorb slow-rate attacks"},
                    {"id":"d08","task":"Enable CAPTCHA / JS challenge at CDN edge","owner":"Cloud Security","sla_min":15,"critical":False,"notes":"Effective against botnet HTTP floods"},
                ]
            },
            {
                "name": "Communication & Recovery",
                "color": "#639922",
                "steps": [
                    {"id":"d09","task":"Post status page update for affected customers","owner":"Communications","sla_min":30,"critical":True,"notes":""},
                    {"id":"d10","task":"Monitor traffic — confirm attack is subsiding","owner":"SOC Tier 1","sla_min":60,"critical":True,"notes":""},
                    {"id":"d11","task":"Gradually restore services — monitor for re-attack","owner":"IT Operations","sla_min":90,"critical":True,"notes":""},
                ]
            },
            {
                "name": "Post-Incident",
                "color": "#555",
                "steps": [
                    {"id":"d12","task":"Analyse attack signatures and update WAF rules","owner":"Cloud Security","sla_min":1440,"critical":True,"notes":""},
                    {"id":"d13","task":"Review and improve DDoS runbook and thresholds","owner":"IR Lead","sla_min":4320,"critical":False,"notes":""},
                    {"id":"d14","task":"Consider DDoS protection contract if not already in place","owner":"CISO","sla_min":10080,"critical":False,"notes":""},
                ]
            },
        ]
    },
    "vuln_exploit": {
        "name": "Vulnerability Exploit",
        "icon": "💥",
        "severity": "CRITICAL",
        "description": "Active exploitation of a known vulnerability (e.g. CVE-2024-38077). May be the entry point for a larger attack.",
        "sla_resolve_hr": 4,
        "phases": [
            {
                "name": "Detection & Triage",
                "color": "#E24B4A",
                "steps": [
                    {"id":"v01","task":"Identify CVE and confirm active exploitation","owner":"SOC Tier 2","sla_min":15,"critical":True,"notes":"Cross-reference with CISA KEV catalogue"},
                    {"id":"v02","task":"Enumerate all affected assets in environment","owner":"IT Operations","sla_min":30,"critical":True,"notes":"Use vulnerability scanner or CMDB"},
                    {"id":"v03","task":"Determine if exploitation has already occurred","owner":"IR Lead","sla_min":30,"critical":True,"notes":"Check for post-exploit indicators: new accounts, lateral movement, data access"},
                    {"id":"v04","task":"Notify CISO and escalate to P1 if exploitation confirmed","owner":"SOC Tier 1","sla_min":15,"critical":True,"notes":""},
                ]
            },
            {
                "name": "Containment",
                "color": "#EF9F27",
                "steps": [
                    {"id":"v05","task":"Apply emergency patch or vendor-recommended mitigations","owner":"IT Operations","sla_min":60,"critical":True,"notes":"If patch not available, implement WAF rule or disable feature"},
                    {"id":"v06","task":"Isolate confirmed-exploited systems","owner":"IR Lead","sla_min":30,"critical":True,"notes":""},
                    {"id":"v07","task":"Block exploit signatures at WAF and IDS/IPS","owner":"IT Operations","sla_min":30,"critical":True,"notes":""},
                    {"id":"v08","task":"Audit logs on affected systems for post-exploit activity","owner":"SOC Tier 2","sla_min":60,"critical":True,"notes":""},
                ]
            },
            {
                "name": "Eradication & Recovery",
                "color": "#378ADD",
                "steps": [
                    {"id":"v09","task":"Remove any backdoors or persistence mechanisms","owner":"Endpoint Security","sla_min":180,"critical":True,"notes":""},
                    {"id":"v10","task":"Reset credentials on affected systems","owner":"IT Operations","sla_min":120,"critical":True,"notes":""},
                    {"id":"v11","task":"Rebuild or restore exploited systems","owner":"IT Operations","sla_min":480,"critical":True,"notes":""},
                    {"id":"v12","task":"Verify patch applied across all affected assets","owner":"IT Operations","sla_min":240,"critical":True,"notes":""},
                ]
            },
            {
                "name": "Post-Incident",
                "color": "#555",
                "steps": [
                    {"id":"v13","task":"Add CVE to internal vulnerability tracker","owner":"SOC Tier 2","sla_min":480,"critical":True,"notes":""},
                    {"id":"v14","task":"Review patch management SLA — was response fast enough?","owner":"CISO","sla_min":4320,"critical":False,"notes":""},
                    {"id":"v15","task":"Complete RCA and update detection rules","owner":"IR Lead","sla_min":4320,"critical":False,"notes":""},
                ]
            },
        ]
    },
}
