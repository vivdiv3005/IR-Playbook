import streamlit as st  
import pandas as pd  
from datetime import datetime

### \--- CONFIGURATION & STYLING ---

st.set\_page\_config(  
page\_title="Incident Response Playbook",  
page\_icon="🚨",  
layout="wide"  
)

### Custom CSS for clean UI anchors

st.markdown("""  
  
.stProgress > div > div > div > div { background-color: #2e7d32; }  
.metric-container { background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin-bottom: 15px; }  
  
""", unsafe\_allow\_html=True)

### \--- PLAYBOOK DEFINITIONS ---

PLAYBOOKS = {  
"Ransomware / Malware Infection": {  
"Incident Commander": "Security Operations Center (SOC) Lead",  
"Communications Lead": "Public Relations (PR) Director",  
"Technical Lead": "Infrastructure / Systems Engineer",  
"Legal Lead": "General Counsel",  
"steps": \[  
{"phase": "Identification", "task": "Isolate infected endpoints from the corporate network immediately.", "role": "Technical Lead"},  
{"phase": "Identification", "task": "Locate and confirm the patient zero device and malware strain.", "role": "Technical Lead"},  
{"phase": "Containment", "task": "Disable compromised user accounts and active directory sync.", "role": "Technical Lead"},  
{"phase": "Containment", "task": "Initiate snapshot backups for unaffected critical systems.", "role": "Technical Lead"},  
{"phase": "Eradication", "task": "Perform full anti-malware sweeps and wipe infected systems.", "role": "Technical Lead"},  
{"phase": "Recovery", "task": "Restore verified clean data backups and force company-wide password resets.", "role": "Incident Commander"},  
{"phase": "Reporting", "task": "Draft a formal communication statement for external stakeholders.", "role": "Communications Lead"},  
{"phase": "Reporting", "task": "Assess regulatory reporting obligations (e.g., GDPR, SEC rules).", "role": "Legal Lead"}  
\]  
},  
"Data Breach / Exfiltration": {  
"Incident Commander": "Data Protection Officer (DPO)",  
"Communications Lead": "Corporate Communications Manager",  
"Technical Lead": "Database Administrator (DBA)",  
"Legal Lead": "Compliance Officer",  
"steps": \[  
{"phase": "Identification", "task": "Review API gateway and database logs to determine breach scope.", "role": "Technical Lead"},  
{"phase": "Containment", "task": "Revoke compromised API keys and rotate database credentials.", "role": "Technical Lead"},  
{"phase": "Containment", "task": "Block malicious IP addresses at the Web Application Firewall (WAF).", "role": "Technical Lead"},  
{"phase": "Eradication", "task": "Patch the software vulnerability or misconfiguration that allowed entry.", "role": "Technical Lead"},  
{"phase": "Recovery", "task": "Verify system integrity and resume standard database operations.", "role": "Technical Lead"},  
{"phase": "Reporting", "task": "Determine if customer notification thresholds are legally triggered.", "role": "Legal Lead"},  
{"phase": "Reporting", "task": "Deploy notification emails to affected users if legally required.", "role": "Communications Lead"}  
\]  
},  
"DDoS Attack": {  
"Incident Commander": "Network Operations Center (NOC) Lead",  
"Communications Lead": "Customer Success Director",  
"Technical Lead": "Network Security Engineer",  
"Legal Lead": "Not Applicable",  
"steps": \[  
{"phase": "Identification", "task": "Analyze traffic spikes and isolate attack patterns (Layer 4 vs Layer 7).", "role": "Technical Lead"},  
{"phase": "Containment", "task": "Activate upstream DDoS mitigation services (e.g., Cloudflare/AWS Shield).", "role": "Technical Lead"},  
{"phase": "Containment", "task": "Implement rate limiting policies on critical origin servers.", "role": "Technical Lead"},  
{"phase": "Recovery", "task": "Monitor edge traffic thresholds to ensure baseline normalization.", "role": "Technical Lead"},  
{"phase": "Reporting", "task": "Post updates to the public Status Page for end-user clarity.", "role": "Communications Lead"}  
\]  
}  
}

### \--- APPLICATION HEADER ---

st.title("🚨 Enterprise Incident Response Playbook")  
st.caption("Interactive simulation, task tracking, and formal sign-off utility.")

### \--- SIDEBAR CONTROL PANEL ---

st.sidebar.header("📋 Incident Metadata")  
incident\_type = st.sidebar.selectbox("Select Playbook Template", list(PLAYBOOKS.keys()))  
incident\_id = st.sidebar.text\_input("Incident Tracking ID", value=f"INC-{datetime.now().strftime('%Y%m%d-%H%M')}")

st.sidebar.divider()  
st.sidebar.subheader("👥 Dynamic Team Assignment")

### Initialize roster state based on chosen playbook template

playbook = PLAYBOOKS\[incident\_type\]  
ic\_owner = st.sidebar.text\_input(f"👤 {playbook\['Incident Commander'\]}", value="Alice Smith")  
tech\_owner = st.sidebar.text\_input(f"💻 {playbook\['Technical Lead'\]}", value="Bob Jones")  
comm\_owner = st.sidebar.text\_input(f"📢 {playbook\['Communications Lead'\]}", value="Charlie Brown")  
legal\_owner = st.sidebar.text\_input(f"⚖️ {playbook\['Legal Lead'\]}", value="Dana White")

### Map roles to assigned personnel

role\_mapping = {  
"Incident Commander": ic\_owner,  
"Technical Lead": tech\_owner,  
"Communications Lead": comm\_owner,  
"Legal Lead": legal\_owner,  
"Not Applicable": "N/A"  
}

### \--- MAIN INTERFACE: TRACKING & CHECKLIST ---

col1, col2 = st.columns(\[2, 1\])

with col1:  
st.subheader(f"Current Playbook: {incident\_type}")

\# Render interactive checklists grouped by IR phases  
checklist\_data = \[\]  
steps = playbook\["steps"\]

for idx, step in enumerate(steps):  
assigned\_person = role\_mapping.get(step\["role"\], "Unassigned")

\# Unique checkbox key based on incident metadata and task index  
checkbox\_label = f"**\[{step\['phase'\]}\]** {step\['task'\]} \\n*Assignee:* `{assigned_person} ({step['role']})`"  
is\_checked = st.checkbox(checkbox\_label, key=f"{incident\_id}*step*{idx}")

checklist\_data.append({  
"Phase": step\["phase"\],  
"Task": step\["task"\],  
"Role": step\["role"\],  
"Assignee": assigned\_person,  
"Completed": is\_checked  
})

with col2:  
st.subheader("📊 Metrics & Actions")

\# Calculate completions metrics  
df\_status = pd.DataFrame(checklist\_data)  
total\_tasks = len(df\_status)  
completed\_tasks = df\_status\["Completed"\].sum()  
progress\_pct = int((completed\_tasks / total\_tasks) \* 100) if total\_tasks > 0 else 0

\# Progress Display Card  
st.markdown(f"""  
  
Incident Progress  
{progress\_pct}% Complete  
{completed\_tasks} of {total\_tasks} response tasks completed.  
  
""", unsafe\_allow\_html=True)  
st.progress(progress\_pct / 100)

st.divider()

\# --- SIGN-OFF BLOCK ---  
st.subheader("✍️ Formal Sign-Off & Closeout")  
signoff\_name = st.text\_input("Approver Name / Electronic Signature")  
signoff\_notes = st.text\_area("Post-Incident Debrief Summary Notes")

ready\_to\_close = completed\_tasks == total\_tasks

if not ready\_to\_close:  
st.warning("⚠️ All playbook tasks must be checked off before formal closure.")

submit\_closure = st.button("Close Incident & Lock Record", disabled=not (ready\_to\_close and signoff\_name))

if submit\_closure:  
st.success(f"🔒 Incident {incident\_id} has been formally closed by {signoff\_name}!")

\# Build CSV log string output for download  
log\_header = f"# INCIDENT AUDIT LOG\\n# ID: {incident\_id}\\n# Type: {incident\_type}\\n# Closed By: {signoff\_name}\\n# Timestamp: {datetime.now().isoformat()}\\n# Notes: {signoff\_notes}\\n\\n"  
csv\_body = df\_status.to\_csv(index=False)  
final\_log = log\_header + csv\_body

st.download\_button(  
label="💾 Download Signed Audit Report (CSV)",  
data=final\_log,  
file\_name=f"{incident\_id}\_final\_report.csv",  
mime="text/csv"  
)
