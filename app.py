import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json, pathlib, re
from playbooks import PLAYBOOKS, TEAM_ROLES

st.set_page_config(
    page_title="IR Playbook",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:600;}
.b-crit{background:#FCEBEB;color:#791F1F;border:1px solid #F09595;}
.b-high{background:#FAEEDA;color:#633806;border:1px solid #EF9F27;}
.b-med {background:#E6F1FB;color:#0C447C;border:1px solid #85B7EB;}
.b-low {background:#EAF3DE;color:#27500A;border:1px solid #97C459;}
.b-ok  {background:#EAF3DE;color:#27500A;border:1px solid #97C459;}
.b-open{background:#F3F3F3;color:#555;border:1px solid #CCC;}
.phase-header{border-radius:8px;padding:.6rem 1rem;margin:1rem 0 .5rem;font-weight:600;font-size:14px;color:#fff;}
.step-card{border-radius:8px;padding:.75rem 1rem;margin-bottom:6px;border:1px solid #E9ECEF;background:#fff;}
.step-done{opacity:.65;background:#F8FFF5;}
.step-crit{border-left:4px solid #E24B4A;}
.kpi{background:#F8F9FA;border-radius:10px;padding:1rem;text-align:center;border:1px solid #E9ECEF;}
.kpi-val{font-size:26px;font-weight:700;line-height:1.1;}
.kpi-lbl{font-size:12px;color:#6C757D;margin-top:3px;}
.signoff-box{background:#EAF3DE;border:1px solid #97C459;border-radius:8px;padding:.6rem 1rem;
             font-size:13px;color:#27500A;margin-top:4px;}
.overdue{background:#FCEBEB;border:1px solid #F09595;border-radius:6px;padding:2px 8px;
         font-size:11px;color:#791F1F;font-weight:600;}
.timeline-item{display:flex;gap:12px;margin-bottom:14px;align-items:flex-start;}
.tl-dot{width:12px;height:12px;border-radius:50%;flex-shrink:0;margin-top:3px;}
</style>
""", unsafe_allow_html=True)

# ── state helpers ────────────────────────────────────────────────
def state_key(incident_id: str, step_id: str, field: str) -> str:
    return f"{incident_id}__{step_id}__{field}"

def init_incident(pb_key: str, incident_id: str):
    pb = PLAYBOOKS[pb_key]
    if f"incident_{incident_id}_init" not in st.session_state:
        for phase in pb["phases"]:
            for step in phase["steps"]:
                k_done   = state_key(incident_id, step["id"], "done")
                k_owner  = state_key(incident_id, step["id"], "owner")
                k_signoff= state_key(incident_id, step["id"], "signoff")
                k_note   = state_key(incident_id, step["id"], "note")
                k_ts     = state_key(incident_id, step["id"], "ts")
                if k_done    not in st.session_state: st.session_state[k_done]    = False
                if k_owner   not in st.session_state: st.session_state[k_owner]   = step["owner"]
                if k_signoff not in st.session_state: st.session_state[k_signoff] = ""
                if k_note    not in st.session_state: st.session_state[k_note]    = ""
                if k_ts      not in st.session_state: st.session_state[k_ts]      = None
        st.session_state[f"incident_{incident_id}_init"] = True
        st.session_state[f"incident_{incident_id}_started"] = datetime.now()

def get_progress(pb_key: str, incident_id: str):
    pb = PLAYBOOKS[pb_key]
    total, done, critical_done, critical_total = 0, 0, 0, 0
    for phase in pb["phases"]:
        for step in phase["steps"]:
            total += 1
            if step["critical"]: critical_total += 1
            if st.session_state.get(state_key(incident_id, step["id"], "done"), False):
                done += 1
                if step["critical"]: critical_done += 1
    return total, done, critical_done, critical_total

def export_report(pb_key: str, incident_id: str) -> str:
    pb     = PLAYBOOKS[pb_key]
    started= st.session_state.get(f"incident_{incident_id}_started", datetime.now())
    lines  = [
        f"INCIDENT RESPONSE REPORT",
        f"========================",
        f"Incident ID : {incident_id}",
        f"Playbook    : {pb['name']}",
        f"Severity    : {pb['severity']}",
        f"Started     : {started.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Exported    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"",
    ]
    total, done, _, _ = get_progress(pb_key, incident_id)
    lines.append(f"Progress: {done}/{total} steps complete ({done/total:.0%})")
    lines.append("")
    for phase in pb["phases"]:
        lines.append(f"\n── {phase['name'].upper()} ──")
        for step in phase["steps"]:
            is_done  = st.session_state.get(state_key(incident_id, step["id"], "done"), False)
            owner    = st.session_state.get(state_key(incident_id, step["id"], "owner"), step["owner"])
            signoff  = st.session_state.get(state_key(incident_id, step["id"], "signoff"), "")
            note     = st.session_state.get(state_key(incident_id, step["id"], "note"), "")
            ts       = st.session_state.get(state_key(incident_id, step["id"], "ts"))
            status   = "✅ DONE" if is_done else "⬜ OPEN"
            ts_str   = ts.strftime("%Y-%m-%d %H:%M") if ts else "—"
            lines.append(f"  [{status}] {step['task']}")
            lines.append(f"          Owner: {owner}  |  Completed: {ts_str}")
            if signoff: lines.append(f"          Sign-off: {signoff}")
            if note:    lines.append(f"          Note: {note}")
    return "\n".join(lines)

# ── sidebar ──────────────────────────────────────────────────────
st.sidebar.title("📋 IR Playbook")
st.sidebar.caption("Interactive incident response checklists")

# Incident selector / creator
st.sidebar.subheader("Active incidents")

if "incidents" not in st.session_state:
    st.session_state.incidents = {}  # {incident_id: pb_key}
if "active_incident" not in st.session_state:
    st.session_state.active_incident = None

with st.sidebar.expander("➕ Open new incident", expanded=not st.session_state.incidents):
    pb_choice = st.selectbox(
        "Incident type",
        list(PLAYBOOKS.keys()),
        format_func=lambda k: f"{PLAYBOOKS[k]['icon']} {PLAYBOOKS[k]['name']}"
    )
    inc_id_input = st.text_input("Incident ID", value=f"INC-{datetime.now().strftime('%Y%m%d-%H%M')}")
    if st.button("Open incident", type="primary", use_container_width=True):
        if inc_id_input and inc_id_input not in st.session_state.incidents:
            st.session_state.incidents[inc_id_input] = pb_choice
            st.session_state.active_incident = inc_id_input
            init_incident(pb_choice, inc_id_input)
            st.rerun()

# List open incidents
if st.session_state.incidents:
    st.sidebar.markdown("---")
    for inc_id, pb_k in list(st.session_state.incidents.items()):
        pb = PLAYBOOKS[pb_k]
        total, done, _, _ = get_progress(pb_k, inc_id)
        pct = int(done/total*100) if total else 0
        is_active = inc_id == st.session_state.active_incident
        label = f"{pb['icon']} {inc_id} ({pct}%)"
        cols = st.sidebar.columns([4,1])
        if cols[0].button(label, use_container_width=True,
                          type="primary" if is_active else "secondary"):
            st.session_state.active_incident = inc_id
            init_incident(pb_k, inc_id)
            st.rerun()
        if cols[1].button("✕", key=f"close_{inc_id}", use_container_width=True):
            del st.session_state.incidents[inc_id]
            if st.session_state.active_incident == inc_id:
                remaining = list(st.session_state.incidents.keys())
                st.session_state.active_incident = remaining[0] if remaining else None
            st.rerun()

st.sidebar.divider()
st.sidebar.subheader("Settings")
show_notes   = st.sidebar.checkbox("Show step notes/hints",   value=True)
show_overdue = st.sidebar.checkbox("Highlight overdue steps", value=True)
compact_done = st.sidebar.checkbox("Collapse completed steps",value=False)

st.sidebar.divider()
st.sidebar.markdown("**SOC Dashboard Series**")
st.sidebar.markdown("✅ SOC SLA · ✅ Threat Map · ✅ Insider Threat\n\n✅ MTTR/MTTD · ✅ CVE Scanner · ✅ Log Detector\n\n✅ IR Playbook ← here")

# ── main area ────────────────────────────────────────────────────
st.title("📋 Incident Response Playbook")

if not st.session_state.incidents or not st.session_state.active_incident:
    st.info("Open a new incident from the sidebar to begin.")
    st.markdown("---")
    st.subheader("Available playbooks")
    cols = st.columns(3)
    for i, (pk, pb) in enumerate(PLAYBOOKS.items()):
        sev_cls = {"CRITICAL":"b-crit","HIGH":"b-high","MEDIUM":"b-med"}.get(pb["severity"],"b-low")
        n_steps = sum(len(p["steps"]) for p in pb["phases"])
        cols[i%3].markdown(f"""
        <div style="border:1px solid #E9ECEF;border-radius:10px;padding:1rem;margin-bottom:10px;">
          <div style="font-size:22px;">{pb['icon']}</div>
          <div style="font-size:15px;font-weight:500;margin:4px 0;">{pb['name']}</div>
          <span class="badge {sev_cls}">{pb['severity']}</span>
          <div style="font-size:12px;color:#666;margin-top:8px;">{pb['description']}</div>
          <div style="font-size:12px;color:#888;margin-top:6px;">{n_steps} steps · {len(pb['phases'])} phases · SLA {pb['sla_resolve_hr']}hr</div>
        </div>""", unsafe_allow_html=True)
    st.stop()

# ── render active incident ───────────────────────────────────────
inc_id = st.session_state.active_incident
pb_key = st.session_state.incidents[inc_id]
pb     = PLAYBOOKS[pb_key]
init_incident(pb_key, inc_id)
started = st.session_state.get(f"incident_{inc_id}_started", datetime.now())

total, done, crit_done, crit_total = get_progress(pb_key, inc_id)
pct        = int(done / total * 100) if total else 0
elapsed    = datetime.now() - started
elapsed_str= f"{int(elapsed.total_seconds()//3600)}h {int((elapsed.total_seconds()%3600)//60)}m"
sev_cls    = {"CRITICAL":"b-crit","HIGH":"b-high","MEDIUM":"b-med"}.get(pb["severity"],"b-low")

# Header
st.markdown(f"""
<div style="background:#F8F9FA;border-radius:12px;padding:1rem 1.5rem;margin-bottom:1rem;
     border:1px solid #E9ECEF;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
  <div>
    <span style="font-size:28px;">{pb['icon']}</span>
    <span style="font-size:20px;font-weight:600;margin-left:10px;">{pb['name']}</span>
    &nbsp;&nbsp;<span class="badge {sev_cls}">{pb['severity']}</span>
    <div style="font-size:13px;color:#666;margin-top:4px;">{pb['description']}</div>
  </div>
  <div style="text-align:right;">
    <div style="font-size:13px;color:#888;">Incident: <b>{inc_id}</b></div>
    <div style="font-size:13px;color:#888;">Opened: {started.strftime('%Y-%m-%d %H:%M')}</div>
    <div style="font-size:13px;color:#888;">Elapsed: <b>{elapsed_str}</b></div>
  </div>
</div>
""", unsafe_allow_html=True)

# KPIs
c1,c2,c3,c4,c5 = st.columns(5)
c1.markdown(f'<div class="kpi"><div class="kpi-val">{pct}%</div><div class="kpi-lbl">Overall progress</div></div>',unsafe_allow_html=True)
c2.markdown(f'<div class="kpi"><div class="kpi-val">{done}/{total}</div><div class="kpi-lbl">Steps complete</div></div>',unsafe_allow_html=True)
c3.markdown(f'<div class="kpi"><div class="kpi-val">{crit_done}/{crit_total}</div><div class="kpi-lbl">Critical steps done</div></div>',unsafe_allow_html=True)
c4.markdown(f'<div class="kpi"><div class="kpi-val">{elapsed_str}</div><div class="kpi-lbl">Time elapsed</div></div>',unsafe_allow_html=True)
sla_ok = elapsed.total_seconds() / 3600 <= pb["sla_resolve_hr"]
c5.markdown(f'<div class="kpi"><div class="kpi-val" style="color:{"#639922" if sla_ok else "#E24B4A"}">{"✓" if sla_ok else "⚠"} {pb["sla_resolve_hr"]}hr</div><div class="kpi-lbl">SLA {"OK" if sla_ok else "AT RISK"}</div></div>',unsafe_allow_html=True)

# Progress bar
st.progress(pct / 100, text=f"{done} of {total} steps completed")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["✅ Checklist", "📊 Dashboard", "📅 Timeline", "📄 Export report"])

# ─── TAB 1 — CHECKLIST ──────────────────────────────────────────
with tab1:
    for phase in pb["phases"]:
        phase_steps  = phase["steps"]
        phase_done   = sum(1 for s in phase_steps if st.session_state.get(state_key(inc_id,s["id"],"done"),False))
        phase_total  = len(phase_steps)
        phase_pct    = int(phase_done/phase_total*100)

        # Phase header
        st.markdown(
            f'<div class="phase-header" style="background:{phase["color"]};">'
            f'{phase["name"]} &nbsp;·&nbsp; {phase_done}/{phase_total} complete &nbsp;'
            f'{"✅" if phase_done==phase_total else ""}</div>',
            unsafe_allow_html=True
        )

        for step in phase_steps:
            k_done    = state_key(inc_id, step["id"], "done")
            k_owner   = state_key(inc_id, step["id"], "owner")
            k_signoff = state_key(inc_id, step["id"], "signoff")
            k_note    = state_key(inc_id, step["id"], "note")
            k_ts      = state_key(inc_id, step["id"], "ts")

            is_done   = st.session_state.get(k_done,  False)
            owner_val = st.session_state.get(k_owner, step["owner"])
            signoff_v = st.session_state.get(k_signoff, "")
            note_v    = st.session_state.get(k_note,  "")
            ts_v      = st.session_state.get(k_ts,    None)

            # SLA overdue check
            overdue = False
            if show_overdue and not is_done and started:
                deadline = started + timedelta(minutes=step["sla_min"])
                overdue  = datetime.now() > deadline

            if compact_done and is_done:
                st.markdown(
                    f'<div style="padding:4px 10px;font-size:12px;color:#888;'
                    f'text-decoration:line-through;background:#F8FFF5;border-radius:6px;margin-bottom:4px;">'
                    f'✅ {step["task"]} — {owner_val}</div>',
                    unsafe_allow_html=True
                )
                continue

            crit_indicator = "🔴 " if step["critical"] and not is_done else ""
            overdue_html   = '<span class="overdue">OVERDUE</span>' if overdue else ""
            card_extra     = "step-done" if is_done else ("step-crit" if step["critical"] else "")

            with st.container():
                st.markdown(
                    f'<div class="step-card {card_extra}">'
                    f'<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:6px;">'
                    f'<span style="font-size:14px;font-weight:{"600" if step["critical"] else "400"};">'
                    f'{crit_indicator}{step["task"]}</span>'
                    f'<span>{overdue_html}</span></div></div>',
                    unsafe_allow_html=True
                )

                col_cb, col_owner, col_sla, col_signoff = st.columns([0.5, 2, 1, 2])

                # Checkbox
                new_done = col_cb.checkbox(
                    "Done", value=is_done, key=f"cb_{inc_id}_{step['id']}",
                    label_visibility="collapsed"
                )
                if new_done != is_done:
                    st.session_state[k_done] = new_done
                    st.session_state[k_ts]   = datetime.now() if new_done else None
                    st.rerun()

                # Owner
                new_owner = col_owner.selectbox(
                    "Owner", TEAM_ROLES,
                    index=TEAM_ROLES.index(owner_val) if owner_val in TEAM_ROLES else 0,
                    key=f"own_{inc_id}_{step['id']}",
                    label_visibility="collapsed"
                )
                if new_owner != owner_val:
                    st.session_state[k_owner] = new_owner

                # SLA target
                sla_txt = "<1h" if step["sla_min"] < 60 else str(step["sla_min"] // 60) + "h"
                col_sla.markdown(
                    f'<div style="font-size:11px;color:#888;padding-top:8px;">SLA: {sla_txt}</div>',
                    unsafe_allow_html=True
                )

                # Sign-off
                new_signoff = col_signoff.text_input(
                    "Sign-off name", value=signoff_v,
                    placeholder="Sign-off by…",
                    key=f"so_{inc_id}_{step['id']}",
                    label_visibility="collapsed"
                )
                if new_signoff != signoff_v:
                    st.session_state[k_signoff] = new_signoff

                # Notes
                if show_notes or note_v:
                    hint = f"💡 {step['notes']}" if step["notes"] else ""
                    new_note = st.text_input(
                        "Note", value=note_v,
                        placeholder=hint or "Add a note…",
                        key=f"nt_{inc_id}_{step['id']}",
                        label_visibility="collapsed"
                    )
                    if new_note != note_v:
                        st.session_state[k_note] = new_note

                if is_done and ts_v:
                    st.markdown(
                        f'<div class="signoff-box">✅ Completed {ts_v.strftime("%Y-%m-%d %H:%M")}'
                        f'{f" · Signed off by {signoff_v}" if signoff_v else ""}</div>',
                        unsafe_allow_html=True
                    )

    # Bulk actions
    st.divider()
    col_ba1, col_ba2, col_ba3 = st.columns(3)
    if col_ba1.button("✅ Mark all complete", use_container_width=True):
        for phase in pb["phases"]:
            for step in phase["steps"]:
                st.session_state[state_key(inc_id, step["id"], "done")] = True
                st.session_state[state_key(inc_id, step["id"], "ts")]   = datetime.now()
        st.rerun()
    if col_ba2.button("↺ Reset all steps", use_container_width=True):
        for phase in pb["phases"]:
            for step in phase["steps"]:
                st.session_state[state_key(inc_id, step["id"], "done")]    = False
                st.session_state[state_key(inc_id, step["id"], "ts")]      = None
                st.session_state[state_key(inc_id, step["id"], "signoff")] = ""
                st.session_state[state_key(inc_id, step["id"], "note")]    = ""
        st.rerun()
    if col_ba3.button("🖨 Jump to export", use_container_width=True):
        st.info("Switch to the Export report tab.")

# ─── TAB 2 — DASHBOARD ──────────────────────────────────────────
with tab2:
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Phase completion")
        phase_names, phase_pcts, phase_colors = [], [], []
        for phase in pb["phases"]:
            pd_done = sum(1 for s in phase["steps"] if st.session_state.get(state_key(inc_id,s["id"],"done"),False))
            pd_tot  = len(phase["steps"])
            phase_names.append(phase["name"])
            phase_pcts.append(int(pd_done/pd_tot*100) if pd_tot else 0)
            phase_colors.append(phase["color"])
        fig_ph = go.Figure(go.Bar(
            x=phase_pcts, y=phase_names, orientation="h",
            marker_color=phase_colors,
            text=[f"{p}%" for p in phase_pcts], textposition="outside",
        ))
        fig_ph.add_vline(x=100, line_dash="dash", line_color="#CCC")
        fig_ph.update_layout(
            xaxis=dict(range=[0,115], title="% complete"),
            yaxis_title="", plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(t=10,b=10,l=0,r=50), height=280,
        )
        st.plotly_chart(fig_ph, use_container_width=True)

    with col_b:
        st.subheader("Step status overview")
        open_crit = sum(1 for ph in pb["phases"] for s in ph["steps"]
                       if s["critical"] and not st.session_state.get(state_key(inc_id,s["id"],"done"),False))
        open_norm = total - done - open_crit
        fig_donut = go.Figure(go.Pie(
            values=[done, open_crit, open_norm],
            labels=["Complete","Open critical","Open normal"],
            marker_colors=["#639922","#E24B4A","#E9ECEF"],
            hole=0.55,
            textinfo="value+label",
        ))
        fig_donut.update_layout(
            paper_bgcolor="white", margin=dict(t=10,b=10,l=0,r=0), height=280,
            showlegend=True, legend=dict(font=dict(size=12)),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    # Owner assignment table
    st.subheader("Steps by owner")
    owner_rows = []
    for phase in pb["phases"]:
        for step in phase["steps"]:
            owner = st.session_state.get(state_key(inc_id,step["id"],"owner"), step["owner"])
            done_ = st.session_state.get(state_key(inc_id,step["id"],"done"),  False)
            owner_rows.append({"owner": owner, "done": done_, "critical": step["critical"]})
    owner_df = pd.DataFrame(owner_rows)
    owner_sum = owner_df.groupby("owner").agg(
        total=("done","count"),
        completed=("done","sum"),
        critical=("critical","sum"),
    ).reset_index()
    owner_sum["pending"]    = owner_sum["total"] - owner_sum["completed"]
    owner_sum["completion"] = (owner_sum["completed"]/owner_sum["total"]*100).round(0).astype(int)
    owner_sum = owner_sum.sort_values("pending", ascending=False)
    st.dataframe(
        owner_sum[["owner","total","completed","pending","critical","completion"]].rename(columns={
            "owner":"Team / Owner","total":"Total steps","completed":"Done",
            "pending":"Pending","critical":"Critical steps","completion":"Completion %"
        }),
        use_container_width=True, hide_index=True
    )

    # Overdue steps
    if show_overdue:
        overdue_steps = []
        for phase in pb["phases"]:
            for step in phase["steps"]:
                is_done_ = st.session_state.get(state_key(inc_id,step["id"],"done"),False)
                if not is_done_:
                    deadline = started + timedelta(minutes=step["sla_min"])
                    if datetime.now() > deadline:
                        overdue_by = (datetime.now() - deadline).total_seconds() / 60
                        overdue_steps.append({
                            "Phase": phase["name"],
                            "Task": step["task"][:60],
                            "Owner": st.session_state.get(state_key(inc_id,step["id"],"owner"), step["owner"]),
                            "Overdue by": f"{overdue_by:.0f} min",
                        })
        if overdue_steps:
            st.subheader(f"⚠️ Overdue steps: {len(overdue_steps)}")
            st.dataframe(pd.DataFrame(overdue_steps), use_container_width=True, hide_index=True)

# ─── TAB 3 — TIMELINE ───────────────────────────────────────────
with tab3:
    st.subheader("Completion timeline")
    completed_steps = []
    for phase in pb["phases"]:
        for step in phase["steps"]:
            ts = st.session_state.get(state_key(inc_id, step["id"], "ts"))
            if ts:
                signoff = st.session_state.get(state_key(inc_id, step["id"], "signoff"), "")
                owner   = st.session_state.get(state_key(inc_id, step["id"], "owner"), step["owner"])
                completed_steps.append({
                    "ts": ts, "phase": phase["name"],
                    "task": step["task"], "owner": owner,
                    "signoff": signoff, "color": phase["color"],
                })
    completed_steps.sort(key=lambda x: x["ts"])

    if not completed_steps:
        st.info("No steps completed yet — timeline will populate as you check off steps.")
    else:
        for cs in completed_steps:
            ts_str = cs["ts"].strftime("%H:%M:%S")
            so_str = f" · Signed off: {cs['signoff']}" if cs["signoff"] else ""
            st.markdown(f"""
            <div class="timeline-item">
              <div class="tl-dot" style="background:{cs['color']};margin-top:4px;"></div>
              <div>
                <div style="font-size:13px;font-weight:500;">{cs['task']}</div>
                <div style="font-size:12px;color:#888;">{cs['phase']} · {cs['owner']} · {ts_str}{so_str}</div>
              </div>
            </div>""", unsafe_allow_html=True)

    # Gantt-style planned vs actual
    st.subheader("Planned SLA schedule")
    gantt_rows = []
    for phase in pb["phases"]:
        for step in phase["steps"]:
            planned_end = started + timedelta(minutes=step["sla_min"])
            ts_ = st.session_state.get(state_key(inc_id, step["id"], "ts"))
            gantt_rows.append({
                "Task":  f"{step['task'][:45]}…" if len(step["task"])>45 else step["task"],
                "Start": started,
                "Finish":planned_end,
                "Phase": phase["name"],
                "Status":"Done" if ts_ else "Overdue" if datetime.now()>planned_end else "Pending",
            })
    gdf = pd.DataFrame(gantt_rows)
    status_colors = {"Done":"#639922","Overdue":"#E24B4A","Pending":"#378ADD"}
    fig_g = px.timeline(
        gdf, x_start="Start", x_end="Finish", y="Task",
        color="Status", color_discrete_map=status_colors,
        labels={"Task":""},
    )
    fig_g.add_vline(x=datetime.now(), line_dash="dash", line_color="#E24B4A",
                    annotation_text="Now", annotation_font_color="#E24B4A")
    fig_g.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=10,b=10,l=0,r=10),
        height=max(300, len(gantt_rows)*22+80),
        xaxis_title="",
    )
    fig_g.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_g, use_container_width=True)

# ─── TAB 4 — EXPORT ─────────────────────────────────────────────
with tab4:
    st.subheader("Export incident report")
    report_text = export_report(pb_key, inc_id)
    st.text_area("Report preview", report_text, height=400)
    col_dl1, col_dl2 = st.columns(2)
    col_dl1.download_button(
        "Download .txt report",
        report_text.encode(),
        f"{inc_id}_ir_report.txt",
        "text/plain",
        use_container_width=True,
    )
    # JSON export
    json_data = {"incident_id": inc_id, "playbook": pb_key, "started": started.isoformat(), "steps": []}
    for phase in pb["phases"]:
        for step in phase["steps"]:
            json_data["steps"].append({
                "id": step["id"], "phase": phase["name"], "task": step["task"],
                "done": st.session_state.get(state_key(inc_id,step["id"],"done"),False),
                "owner": st.session_state.get(state_key(inc_id,step["id"],"owner"),step["owner"]),
                "signoff": st.session_state.get(state_key(inc_id,step["id"],"signoff"),""),
                "note": st.session_state.get(state_key(inc_id,step["id"],"note"),""),
                "completed_at": st.session_state.get(state_key(inc_id,step["id"],"ts"),None) and
                                st.session_state[state_key(inc_id,step["id"],"ts")].isoformat(),
            })
    col_dl2.download_button(
        "Download .json report",
        json.dumps(json_data, indent=2).encode(),
        f"{inc_id}_ir_report.json",
        "application/json",
        use_container_width=True,
    )

st.divider()
st.caption("IR Playbook · SOC Dashboard Series #7 · Built with Streamlit")
