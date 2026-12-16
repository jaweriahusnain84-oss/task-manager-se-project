# Task Manager App — Software Engineering Project

A simple browser-based task manager built with Python, Flask and SQLite.

## Technologies
- Python and Flask: backend and application logic
- HTML: webpage structure
- CSS: design and layout
- SQLite: local database

## Features
- Register, log in and log out
- Add, view, edit and delete personal tasks
- Set task priority, due date and a simple category
- Mark tasks Pending or Complete
- Search tasks by title
- Filter by priority and status
- Show due-today and overdue labels
- Store passwords as hashes

## Database
The project uses only two database tables:
- `users`: stores account details
- `tasks`: stores tasks and includes `user_id` to link each task to its owner

The `category` value is stored directly in the `tasks` table as text. There are no separate Category or Notification tables in this simple version.

`schema.sql` contains the database structure. When you run the application, it reads this file and creates the tables automatically in `task_manager.db` if they do not already exist. You do not need to create the database manually.

A short ERD description is included in `documentation_ERD.txt` so the project documentation matches the actual code.

## Project structure
```text
Task_Manager_SE_Project/
├── app.py
├── schema.sql
├── requirements.txt
├── README.md
├── documentation_ERD.txt
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── task_form.html
│   └── tasks.html
└── static/
    └── style.css
```

The `task_manager.db` file is generated automatically the first time the application runs.

## Run the project
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create a virtual environment:
   - Windows: `py -m venv venv`
   - Activate: `venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv`
   - Activate: `source venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Run: `python app.py`
6. Open `http://127.0.0.1:5000` in your browser.

## Suggested work division for three members
- Member 1: database, registration and login
- Member 2: task creation, editing, deletion and status
- Member 3: HTML/CSS interface, testing and documentation

## Academic project limitations
This is a local academic prototype. It does not include cloud sync, team collaboration, notifications or an admin dashboard. Before public deployment, replace the Flask secret key, disable debug mode and configure HTTPS and a production server.
