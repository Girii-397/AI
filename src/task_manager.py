# cspell:ignore lastrowid selectbox
import streamlit as st
import sqlite3
from datetime import datetime, date
import os

class TaskManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Initialize the tasks database"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    due_date DATE,
                    completed BOOLEAN DEFAULT FALSE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

    def add_task(self, title, description="", due_date=None):
        """Add a new task"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                'INSERT INTO tasks (title, description, due_date) VALUES (?, ?, ?)',
                (title, description, due_date.isoformat() if due_date else None)
            )
            return conn.lastrowid

    def get_tasks(self, include_completed=True):
        """Get all tasks"""
        with sqlite3.connect(self.db_path) as conn:
            if include_completed:
                cursor = conn.execute('SELECT * FROM tasks ORDER BY due_date ASC, created_at DESC')
            else:
                cursor = conn.execute('SELECT * FROM tasks WHERE completed = FALSE ORDER BY due_date ASC, created_at DESC')
            return cursor.fetchall()

    def update_task(self, task_id, title=None, description=None, due_date=None, completed=None):
        """Update a task"""
        updates = []
        params = []
        if title is not None:
            updates.append('title = ?')
            params.append(title)
        if description is not None:
            updates.append('description = ?')
            params.append(description)
        if due_date is not None:
            updates.append('due_date = ?')
            params.append(due_date.isoformat() if due_date else None)
        if completed is not None:
            updates.append('completed = ?')
            params.append(completed)

        if updates:
            query = f'UPDATE tasks SET {", ".join(updates)} WHERE id = ?'
            params.append(task_id)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(query, params)

    def delete_task(self, task_id):
        """Delete a task"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
def _render_edit_form(task_id, title, description, due_date, task_manager):
    """Render the edit form for a task"""
    if st.session_state.get(f"edit_mode_{task_id}", False):
        st.markdown("---")
        with st.form(f"edit_form_{task_id}"):
            new_title = st.text_input("Title", value=title, max_chars=100)
            new_description = st.text_area("Description", value=description or "", max_chars=500)
            new_due_date = st.date_input(
                "Due Date",
                value=date.fromisoformat(due_date) if due_date else None,
                min_value=date.today()
            )

            col1, col2 = st.form_submit_button("Save"), st.form_submit_button("Cancel")

            if col1 and new_title.strip():
                task_manager.update_task(
                    task_id,
                    title=new_title.strip(),
                    description=new_description.strip() if new_description else "",
                    due_date=new_due_date
                )
                del st.session_state[f"edit_mode_{task_id}"]
                st.success("Task updated!")
                st.rerun()

            if col2:
                del st.session_state[f"edit_mode_{task_id}"]
                st.rerun()

def render_task_manager():
    """Render task management interface"""
    st.title("📝 Task Management")

    # Initialize task manager
    db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'tasks.db')
    task_manager = TaskManager(db_path)

    # Add new task form
    st.subheader("➕ Add New Task")
    with st.form("add_task_form"):
        title = st.text_input("Task Title", max_chars=100)
        description = st.text_area("Description (optional)", max_chars=500)
        due_date = st.date_input("Due Date (optional)", value=None, min_value=date.today())

        submitted = st.form_submit_button("Add Task")
        if submitted and title.strip():
            task_id = task_manager.add_task(
                title.strip(),
                description.strip() if description else "",
                due_date
            )
            st.success(f"Task '{title}' added successfully!")
            st.rerun()

    # Task list
    st.subheader("📋 Your Tasks")

    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        show_completed = st.checkbox("Show completed tasks", value=False)
    with col2:
        sort_by = st.selectbox("Sort by:", ["Due Date", "Created Date"], index=0)

    if (tasks := task_manager.get_tasks(include_completed=show_completed)):
        # Group tasks by status
        pending_tasks = [t for t in tasks if not t[4]]  # completed is index 4
        completed_tasks = [t for t in tasks if t[4]]

        if pending_tasks:
            st.subheader("⏳ Pending Tasks")
            for task in pending_tasks:
                render_task_card(task, task_manager)

        if completed_tasks and show_completed:
            st.subheader("✅ Completed Tasks")
            for task in completed_tasks:
                render_task_card(task, task_manager, completed=True)
    else:
        st.info("No tasks found. Add your first task above!")

def render_task_card(task, task_manager, completed=False):
    """Render a single task card"""
    task_id, title, description, due_date, completed_status, created_at = task

    # Color coding based on due date
    card_color = ""
    if due_date:
        due = date.fromisoformat(due_date)
        today = date.today()
        if due < today and not completed_status:
            card_color = "⚠️"  # Overdue
        elif due == today and not completed_status:
            card_color = "📅"  # Due today
        elif (due - today).days <= 3 and not completed_status:
            card_color = "🔥"  # Due soon

    with st.container():
        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            # Task title and description
            if completed_status:
                st.markdown(f"~~{title}~~")
            else:
                st.markdown(f"{card_color} **{title}**")

            if description:
                st.caption(description)

            if due_date:
                st.caption(f"Due: {due_date}")

            st.caption(f"Created: {created_at.split(' ')[0]}")

        with col2:
            # Complete/Incomplete toggle
            if st.button("↩️" if completed_status else "✅",
                        key=f"toggle_{task_id}",
                        help="Mark as pending" if completed_status else "Mark as completed"):
                task_manager.update_task(task_id, completed=not completed_status)
                st.rerun()

        with col3:
            # Edit and Delete buttons
            if st.button("✏️", key=f"edit_{task_id}", help="Edit task"):
                st.session_state[f"edit_mode_{task_id}"] = True

            if st.button("🗑️", key=f"delete_{task_id}", help="Delete task"):
                task_manager.delete_task(task_id)
                st.success("Task deleted!")
                st.rerun()

        # Edit form (shown when edit button is clicked)
        _render_edit_form(task_id, title, description, due_date, task_manager)

        st.markdown("---")