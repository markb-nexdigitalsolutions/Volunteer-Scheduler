import json
from copy import deepcopy
from datetime import datetime
from typing import Dict, List

import streamlit as st

st.set_page_config(page_title="Volunteer Scheduler", page_icon="🗓️", layout="wide")

# -----------------------------
# Defaults (mirrors your HTML)
# -----------------------------
DEFAULT_VOLUNTEERS = [
    {"id": 1, "name": "Sarah Johnson", "skills": ["Choir", "Children"]},
    {"id": 2, "name": "Mike Chen", "skills": ["Ushers", "Media"]},
    {"id": 3, "name": "Emily Davis", "skills": ["Hospitality", "Children"]},
]

DEFAULT_TASKS = [
    {"id": "choir",        "name": "Choir",               "icon": "🎵", "time": "9:00 AM - 10:30 AM", "color": "linear-gradient(90deg,#a78bfa,#f472b6)"},
    {"id": "ushers",       "name": "Ushers",              "icon": "🚪", "time": "8:30 AM - 12:00 PM", "color": "linear-gradient(90deg,#60a5fa,#22d3ee)"},
    {"id": "children",     "name": "Children's Ministry", "icon": "👶", "time": "9:00 AM - 11:30 AM", "color": "linear-gradient(90deg,#34d399,#10b981)"},
    {"id": "hospitality",  "name": "Hospitality",         "icon": "☕", "time": "8:00 AM - 12:30 PM", "color": "linear-gradient(90deg,#fb923c,#ef4444)"},
    {"id": "media",        "name": "Media Team",          "icon": "🎥", "time": "8:00 AM - 12:00 PM", "color": "linear-gradient(90deg,#818cf8,#a78bfa)"},
    {"id": "worship",      "name": "Worship Team",        "icon": "🎸", "time": "8:30 AM - 11:00 AM", "color": "linear-gradient(90deg,#14b8a6,#3b82f6)"},
]

DEFAULT_SCHEDULES = {
    "sunday-service": {
        "name": "Sunday Service",
        "tasks": deepcopy(DEFAULT_TASKS),
        "assignments": {}  # task_id -> [volunteer_ids]
    }
}


# -----------------------------
# State init
# -----------------------------
def init_state():
    st.session_state.setdefault("volunteers", deepcopy(DEFAULT_VOLUNTEERS))
    st.session_state.setdefault("schedules", deepcopy(DEFAULT_SCHEDULES))
    st.session_state.setdefault("current_schedule_id", "sunday-service")

init_state()


# -----------------------------
# Helpers
# -----------------------------
def get_current_schedule() -> Dict:
    return st.session_state["schedules"][st.session_state["current_schedule_id"]]

def volunteer_name_map() -> Dict[int, str]:
    return {v["id"]: v["name"] for v in st.session_state["volunteers"]}

def next_volunteer_id() -> int:
    vids = [v["id"] for v in st.session_state["volunteers"]]
    return max(vids, default=0) + 1

def task_ids(schedule: Dict) -> List[str]:
    return [t["id"] for t in schedule["tasks"]]

def reset_to_default():
    st.session_state["volunteers"] = deepcopy(DEFAULT_VOLUNTEERS)
    st.session_state["schedules"] = deepcopy(DEFAULT_SCHEDULES)
    st.session_state["current_schedule_id"] = "sunday-service"


# -----------------------------
# Header
# -----------------------------
st.markdown("""
<div style="
  padding:1.4rem;border-radius:16px;
  background:linear-gradient(135deg,#e0e7ff 0%,#c7d2fe 40%,#bfdbfe 100%);
  border:1px solid #e5e7eb;">
  <h1 style="margin:0;color:#111827;font-weight:800;">🗓️ Volunteer Scheduler</h1>
  <p style="margin:.4rem 0 0 0;color:#4b5563;">Drag-and-drop vibe, Streamlit-simple: assign volunteers to ministry roles, manage multiple schedules, and export JSON.</p>
</div>
""", unsafe_allow_html=True)

st.write("")


# -----------------------------
# Schedule Management Bar
# -----------------------------
bar = st.container()
with bar:
    c1, c2 = st.columns([1.4, 2.6])
    with c1:
        schedule_ids = list(st.session_state["schedules"].keys())
        schedule_labels = [st.session_state["schedules"][sid]["name"] for sid in schedule_ids]
        current_index = schedule_ids.index(st.session_state["current_schedule_id"])
        new_index = st.selectbox("Current Schedule", range(len(schedule_ids)),
                                 format_func=lambda i: schedule_labels[i], index=current_index)
        if new_index != current_index:
            st.session_state["current_schedule_id"] = schedule_ids[new_index]

    with c2:
        colA, colB, colC, colD, colE = st.columns(5)
        with colA:
            if st.button("＋ New Schedule", use_container_width=True):
                with st.form("new_schedule_form"):
                    name = st.text_input("Schedule name", value="New Schedule")
                    submitted = st.form_submit_button("Create")
                    if submitted and name.strip():
                        sid = "".join(ch for ch in name.lower().replace(" ", "-") if ch.isalnum() or ch == "-")
                        if sid in st.session_state["schedules"]:
                            st.warning("A schedule with this name already exists.")
                        else:
                            st.session_state["schedules"][sid] = {
                                "name": name.strip(),
                                "tasks": deepcopy(DEFAULT_TASKS),
                                "assignments": {}
                            }
                            st.session_state["current_schedule_id"] = sid
                            st.rerun()

        with colB:
            if st.button("✏️ Edit Name", use_container_width=True):
                cur = get_current_schedule()
                with st.form("edit_schedule_form"):
                    name = st.text_input("Edit schedule name", value=cur["name"])
                    sub = st.form_submit_button("Save")
                    if sub and name.strip():
                        cur["name"] = name.strip()
                        st.rerun()

        with colC:
            if st.button("🗑️ Remove", use_container_width=True):
                if len(st.session_state["schedules"]) <= 1:
                    st.warning("Cannot remove the last schedule.")
                else:
                    cur_id = st.session_state["current_schedule_id"]
                    del st.session_state["schedules"][cur_id]
                    st.session_state["current_schedule_id"] = list(st.session_state["schedules"].keys())[0]
                    st.rerun()

        with colD:
            if st.button("＋ Add Task", use_container_width=True):
                with st.form("add_task_form"):
                    name = st.text_input("Task name")
                    time = st.text_input("Time", value="TBD")
                    icon = st.text_input("Emoji icon", value="📋")
                    sub = st.form_submit_button("Add task")
                    if sub and name.strip():
                        cur = get_current_schedule()
                        tid = "".join(ch for ch in name.lower().replace(" ", "-") if ch.isalnum() or ch == "-")
                        if any(t["id"] == tid for t in cur["tasks"]):
                            st.warning("A task with this name already exists.")
                        else:
                            colors = [
                                "linear-gradient(90deg,#a78bfa,#f472b6)",
                                "linear-gradient(90deg,#60a5fa,#22d3ee)",
                                "linear-gradient(90deg,#34d399,#10b981)",
                                "linear-gradient(90deg,#fb923c,#ef4444)",
                                "linear-gradient(90deg,#818cf8,#a78bfa)",
                                "linear-gradient(90deg,#14b8a6,#3b82f6)",
                                "linear-gradient(90deg,#ef4444,#f472b6)",
                                "linear-gradient(90deg,#f59e0b,#fb923c)",
                            ]
                            color = colors[len(cur["tasks"]) % len(colors)]
                            cur["tasks"].append({"id": tid, "name": name.strip(), "time": time.strip(), "icon": icon or "📋", "color": color})
                            st.rerun()

        with colE:
            if st.button("🔄 Reset to Default", use_container_width=True):
                reset_to_default()
                st.success("Reset complete.")
                st.rerun()


# -----------------------------
# Main layout
# -----------------------------
left, right = st.columns([1, 2.2], gap="large")

# ---- Volunteers Panel
with left:
    st.markdown("### 👥 Available Volunteers")

    # Show only unassigned volunteers for the current schedule
    cur = get_current_schedule()
    assigned_ids = set(v_id for ids in cur["assignments"].values() for v_id in ids)
    available = [v for v in st.session_state["volunteers"] if v["id"] not in assigned_ids]

    for v in available:
        with st.container():
            st.markdown(
                f"""
                <div style="background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;
                            padding:12px;border-radius:12px;margin-bottom:10px;">
                  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;">
                    <div style="flex:1;">
                      <div style="font-weight:600;">{v["name"]}</div>
                      <div style="opacity:.9;font-size:.85rem;margin-top:4px;">Skills: {", ".join(v["skills"]) or "-"}</div>
                    </div>
                    <div style="display:flex;gap:6px;">
                      <form action="#" method="post"></form>
                    </div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            cA, cB, cC = st.columns([1,1,1])
            with cA:
                # Assign to task select
                task_options = [(t["name"], t["id"]) for t in cur["tasks"]]
                tsel = st.selectbox(f"Assign {v['name']} to…", ["— choose —"] + [n for n, _ in task_options], key=f"assign_sel_{v['id']}")
                if tsel != "— choose —":
                    tid = dict(task_options)[tsel]
                    cur["assignments"].setdefault(tid, [])
                    if v["id"] not in cur["assignments"][tid]:
                        cur["assignments"][tid].append(v["id"])
                        st.rerun()
            with cB:
                if st.button("✏️ Edit", key=f"edit_v_{v['id']}"):
                    with st.form(f"edit_vol_{v['id']}"):
                        new_name = st.text_input("Name", value=v["name"])
                        new_skills = st.text_input("Skills (comma-separated)", value=", ".join(v["skills"]))
                        sub = st.form_submit_button("Save")
                        if sub:
                            v["name"] = new_name.strip() or v["name"]
                            v["skills"] = [s.strip() for s in new_skills.split(",") if s.strip()]
                            st.rerun()
            with cC:
                if st.button("🗑️ Remove", key=f"del_v_{v['id']}"):
                    # Remove globally + from all schedules
                    st.session_state["volunteers"] = [x for x in st.session_state["volunteers"] if x["id"] != v["id"]]
                    for sched in st.session_state["schedules"].values():
                        for k in list(sched["assignments"].keys()):
                            sched["assignments"][k] = [vid for vid in sched["assignments"][k] if vid != v["id"]]
                            if not sched["assignments"][k]:
                                del sched["assignments"][k]
                    st.rerun()

    st.button("＋ Add Volunteer", use_container_width=True, key="add_vol")
    if st.session_state.get("add_vol"):
        with st.form("add_vol_form", clear_on_submit=True):
            name = st.text_input("Volunteer name")
            skills = st.text_input("Skills (comma-separated)", value="")
            submitted = st.form_submit_button("Add")
            if submitted and name.strip():
                st.session_state["volunteers"].append({
                    "id": next_volunteer_id(),
                    "name": name.strip(),
                    "skills": [s.strip() for s in skills.split(",") if s.strip()]
                })
                st.rerun()


# ---- Schedule Grid
with right:
    st.markdown("### 📅 Sunday Schedule (current)")
    top_actions = st.columns([1,1,1,1])
    with top_actions[0]:
        if st.button("🧹 Clear All Assignments", use_container_width=True):
            cur["assignments"] = {}
            st.rerun()
    with top_actions[1]:
        # Save all schedules as JSON (download)
        all_data = {
            "volunteers": st.session_state["volunteers"],
            "schedules": st.session_state["schedules"]
        }
        st.download_button(
            "💾 Save All (JSON)",
            data=json.dumps(all_data, indent=2).encode("utf-8"),
            file_name="volunteer-schedules.json",
            mime="application/json",
            use_container_width=True
        )
    with top_actions[2]:
        # Load JSON
        uploaded = st.file_uploader("Load JSON", type=["json"], label_visibility="collapsed")
        if uploaded:
            try:
                data = json.loads(uploaded.read().decode("utf-8"))
                st.session_state["volunteers"] = data.get("volunteers", deepcopy(DEFAULT_VOLUNTEERS))
                st.session_state["schedules"] = data.get("schedules", deepcopy(DEFAULT_SCHEDULES))
                # ensure current schedule id still exists
                if st.session_state["current_schedule_id"] not in st.session_state["schedules"]:
                    st.session_state["current_schedule_id"] = list(st.session_state["schedules"].keys())[0]
                st.success("Loaded schedules from JSON.")
                st.rerun()
            except Exception as e:
                st.error(f"Failed to load JSON: {e}")
    with top_actions[3]:
        st.caption(f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    st.write("")

    # Render each task as a card with multiselect of volunteers assigned
    vm = volunteer_name_map()
    cur = get_current_schedule()
    grid_cols = st.columns(3)

    for i, task in enumerate(cur["tasks"]):
        col = grid_cols[i % 3]
        with col:
            st.markdown(
                f"""
                <div style="background:{task['color']};color:#fff;padding:12px;border-top-left-radius:12px;border-top-right-radius:12px;">
                  <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                      <div style="font-weight:700;">{task['icon']} {task['name']}</div>
                      <div style="opacity:.9;font-size:.85rem;">{task['time']}</div>
                    </div>
                    <div style="opacity:.85;font-size:.9rem;"></div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            box = st.container(border=True)
            with box:
                # current selection as names
                current_ids = cur["assignments"].get(task["id"], [])
                current_names = [vm.get(vid, f"ID:{vid}") for vid in current_ids]

                # options are all volunteers; selected are those assigned
                all_names = [v["name"] for v in st.session_state["volunteers"]]
                new_names = st.multiselect("Assigned volunteers", all_names, current_names, key=f"ms_{task['id']}")

                # Map names back to ids
                name_to_id = {v["name"]: v["id"] for v in st.session_state["volunteers"]}
                new_ids = [name_to_id[n] for n in new_names if n in name_to_id]

                # Update assignment
                cur["assignments"][task["id"]] = new_ids if new_ids else []
                if not cur["assignments"][task["id"]]:
                    del cur["assignments"][task["id"]]

                cta1, cta2 = st.columns([1,1])
                with cta1:
                    if st.button("✏️ Edit Task", key=f"edit_t_{task['id']}"):
                        with st.form(f"edit_task_form_{task['id']}"):
                            new_name = st.text_input("Task name", value=task["name"])
                            new_time = st.text_input("Time", value=task["time"])
                            new_icon = st.text_input("Emoji icon", value=task["icon"])
                            sub = st.form_submit_button("Save")
                            if sub:
                                task["name"] = new_name.strip() or task["name"]
                                task["time"] = new_time.strip() or task["time"]
                                task["icon"] = new_icon or task["icon"]
                                st.rerun()
                with cta2:
                    if st.button("🗑️ Remove Task", key=f"del_t_{task['id']}"):
                        # remove task
                        cur["tasks"] = [t for t in cur["tasks"] if t["id"] != task["id"]]
                        if task["id"] in cur["assignments"]:
                            del cur["assignments"][task["id"]]
                        st.rerun()


# -----------------------------
# Schedule Summary
# -----------------------------
st.write("---")
st.markdown("### 📋 Schedule Summary")

cur = get_current_schedule()
if not cur["assignments"]:
    st.info("No volunteers assigned yet. Use the volunteer panel and task cards to assign people.")
else:
    cols = st.columns(3)
    items = list(cur["assignments"].items())
    for i, (tid, vids) in enumerate(items):
        t = next((x for x in cur["tasks"] if x["id"] == tid), {"name": tid})
        with cols[i % 3]:
            st.markdown(
                f"<div style='background:#f8fafc;padding:12px;border-radius:10px;'>"
                f"<div style='font-weight:700;color:#111827;margin-bottom:6px;'>{t['name']}</div>"
                + "".join(f"<div style='color:#374151;font-size:.95rem;'>• {vm.get(v, f'ID:{v}')}</div>" for v in vids)
                + "</div>",
                unsafe_allow_html=True
            )
