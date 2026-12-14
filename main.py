from db_config import DB_PATH, init_db
from operations import (
    create_note,
    create_user,
    delete_note,
    get_note_by_id,
    list_notes,
    list_users,
    update_note,
)


def print_menu() -> None:
    """ব্যবহারকারীর জন্য মেনু প্রদর্শন করে।"""
    print("\n=== Study Notes Backend (SQLite) ===")
    print("1. Create User")
    print("2. List Users")
    print("3. Create Note")
    print("4. List Notes")
    print("5. View Note by ID")
    print("6. Update Note")
    print("7. Delete Note")
    print("0. Exit")


def handle_create_user() -> None:
    username = input("Username (min 3 chars): ").strip()
    email = input("Email: ").strip()
    user_id = create_user(username=username, email=email)
    print(f"[OK] User created with ID: {user_id}")


def handle_list_users() -> None:
    users = list_users()
    if not users:
        print("[INFO] No users found.")
        return
    for user in users:
        print(f"ID: {user['id']} | Username: {user['username']} | Email: {user['email']}")


def handle_create_note() -> None:
    user_id = int(input("User ID: ").strip())
    title = input("Title (3-120 chars): ").strip()
    content = input("Content: ").strip()
    priority_raw = input("Priority (1-5, default 2): ").strip()
    priority = int(priority_raw) if priority_raw else 2
    status_raw = input("Status (draft/published/archived, default draft): ").strip()
    status = status_raw if status_raw else "draft"

    note_id = create_note(
        user_id=user_id,
        title=title,
        content=content,
        priority=priority,
        status=status,
    )
    print(f"[OK] Note created with ID: {note_id}")


def handle_list_notes() -> None:
    status_filter = input("Filter by status (press Enter for all): ").strip()
    status = status_filter if status_filter else None
    notes = list_notes(status=status)
    if not notes:
        print("[INFO] No notes found.")
        return
    for note in notes:
        print(
            f"ID: {note['id']} | User: {note['user_id']} | "
            f"Title: {note['title']} | Priority: {note['priority']} | Status: {note['status']}"
        )


def handle_view_note() -> None:
    note_id = int(input("Note ID: ").strip())
    note = get_note_by_id(note_id)
    if not note:
        print("[INFO] Note not found.")
        return
    print(f"\n--- Note #{note['id']} ---")
    print(f"Title    : {note['title']}")
    print(f"Status   : {note['status']} | Priority: {note['priority']}")
    print(f"Updated  : {note['updated_at']}")
    print(f"Content  :\n{note['content']}")


def handle_update_note() -> None:
    note_id = int(input("Note ID to update: ").strip())
    title = input("New Title (press Enter to skip): ").strip()
    content = input("New Content (press Enter to skip): ").strip()
    priority_raw = input("New Priority 1-5 (press Enter to skip): ").strip()
    status_raw = input("New Status draft/published/archived (press Enter to skip): ").strip()

    updated = update_note(
        note_id=note_id,
        title=title if title else None,
        content=content if content else None,
        priority=int(priority_raw) if priority_raw else None,
        status=status_raw if status_raw else None,
    )
    if updated:
        print("[OK] Note updated.")
    else:
        print("[INFO] Note not found or no changes made.")


def handle_delete_note() -> None:
    note_id = int(input("Note ID to delete: ").strip())
    deleted = delete_note(note_id)
    if deleted:
        print("[OK] Note deleted.")
    else:
        print("[INFO] Note not found.")


def main() -> None:
    """অ্যাপ্লিকেশন শুরু করে এবং ডেটাবেজ প্রস্তুত রাখে।"""
    init_db()
    print(f"Database ready: {DB_PATH}")

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                handle_create_user()
            elif choice == "2":
                handle_list_users()
            elif choice == "3":
                handle_create_note()
            elif choice == "4":
                handle_list_notes()
            elif choice == "5":
                handle_view_note()
            elif choice == "6":
                handle_update_note()
            elif choice == "7":
                handle_delete_note()
            elif choice == "0":
                print("Exiting. Good luck with your project!")
                break
            else:
                print("[WARN] Invalid choice. Please enter a valid number.")
        except ValueError as exc:
            print(f"[ERROR] {exc}")
        except KeyboardInterrupt:
            print("\nExiting.")
            break


if __name__ == "__main__":
    main()