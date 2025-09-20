# 🗓️ Volunteer Scheduler

Assign volunteers to ministry roles, manage multiple schedules (e.g., Sunday Service, Midweek), and export/import everything as JSON.  
Built with Streamlit for quick deployment and non-technical editing.

---

## ✨ Features
- Multiple **Schedules** with easy switching (create, rename, delete)
- **Tasks** per schedule (add, edit, remove)
- **Volunteers** (add, edit, remove)
- Assign volunteers to tasks via multiselect
- **Clear all assignments** quickly
- **Export/Import JSON** (share or restore your schedules later)

> Note: Streamlit doesn’t support native drag-and-drop between containers; this app uses intuitive selectors to achieve the same result reliably on web & mobile.

---

## 🚀 Run locally

```bash
git clone https://github.com/<your-username>/volunteer-scheduler.git
cd volunteer-scheduler
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
