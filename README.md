# 📝 Note Management System

A simple command-line-based Note Management System built with **Python and SQLite**. This project demonstrates how to implement fundamental database operations (CRUD) using Python's built-in `sqlite3` module.

The application allows users to create, view, search, update, and delete notes while storing data persistently in an SQLite database.

## 🚀 Features

- **Create Notes:** Add new notes with a title, content, and status.
- **View Notes:** Display all saved notes.
- **Search Notes:** Retrieve a specific note using its ID.
- **Filter Notes:** Filter notes based on their status.
- **Update Notes:** Modify existing note information.
- **Delete Notes:** Remove notes from the database.
- **User Management:** Create and list users.
- **Persistent Storage:** Store application data using SQLite.
- **Database Integration:** Execute SQL queries through Python's `sqlite3` module.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic |
| SQLite | Database management |
| SQL | Database queries |
| sqlite3 | Python database interface |

## 📂 Project Structure

```text
Note-Management-System/
│
├── main.py
├── operations.py
├── db_config.py
├── study_notes.db
├── README.md
└── .gitignore
```

*Note: The actual file structure may vary depending on your implementation.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/meherazhosensiam/Note-Management-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Note-Management-System
```

### 3. Run the Application

```bash
python main.py
```

**Requirements:** Python 3.x. No external database package is required because SQLite is included in Python's standard library.

## 📋 Application Menu

The application provides an interactive command-line interface:

```text
=== Study Notes Backend (SQLite) ===

1. Create User
2. List Users
3. Create Note
4. List Notes
5. View Note by ID
6. Update Note
7. Delete Note
0. Exit

Choose an option:
```

## 🗄️ Database Operations (CRUD)

This project implements the four fundamental CRUD operations:

| Operation | SQL Command | Description |
|---|---|---|
| Create | INSERT | Add new records |
| Read | SELECT | Retrieve stored records |
| Update | UPDATE | Modify existing records |
| Delete | DELETE | Remove records |

## 🎯 Learning Objectives

This project was developed to gain practical experience with:

- Python database programming.
- SQLite database connectivity.
- SQL queries and database operations.
- CRUD implementation.
- Database table creation and management.
- Handling user input and application logic.
- Managing database connections and transactions.
- Building interactive CLI applications.

## 🔮 Future Improvements

Potential improvements for future versions:

- [ ] Build a web interface using HTML and CSS.
- [ ] Integrate the application with FastAPI.
- [ ] Implement RESTful API endpoints.
- [ ] Add user authentication.
- [ ] Add input validation and error handling.
- [ ] Implement pagination for notes.
- [ ] Add note categories and timestamps.
- [ ] Introduce automated unit testing.

## 👨‍💻 Author

**Meheraz Hossen Siyam**

- GitHub: [@meherazhosensiam](https://github.com/meherazhosensiam)
- Blog: [Portfolio](https://meherazhossensiyam.blogspot.com/)

## 📄 License

This project is open-source and available under the MIT License. Add a LICENSE file to the repository if you intend to distribute it under this license.
