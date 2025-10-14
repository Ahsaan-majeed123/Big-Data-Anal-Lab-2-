"""
Main module for HDFS-based CRUD Application
This module provides a command-line interface for performing CRUD operations
on user data stored in Hadoop HDFS (Hadoop Distributed File System)
"""

from database import db  # Import database connection handler for HDFS
from hdfs_operations import HDFSClient  # Import HDFS client for file operations
import json  # Import JSON module for data serialization/deserialization


class UserCRUD:
    """
    User CRUD operations using HDFS as storage backend
    Provides Create, Read, Update, Delete functionality for user data
    """

    def __init__(self):
        # Initialize HDFS client for user operations
        self.hdfs_client = db.get_collection('users')
        if self.hdfs_client is None:
            raise Exception("HDFS client not available!")

    def create_user(self, user_data: dict) -> str:
        # Create new user in HDFS storage
        print("Creating new user in HDFS...")
        return self.hdfs_client.create_user(user_data)

    def get_all_users(self) -> list:
        # Retrieve all users from HDFS storage
        print("Retrieving all users from HDFS...")
        return self.hdfs_client.get_all_users()

    def get_user_by_id(self, user_id: str) -> dict:
        # Get specific user by ID from HDFS
        print(f"Retrieving user with ID: {user_id} from HDFS...")
        return self.hdfs_client.get_user_by_id(user_id)

    def update_user(self, user_id: str, update_data: dict) -> bool:
        # Update existing user information in HDFS
        print(f"Updating user {user_id} in HDFS...")
        return self.hdfs_client.update_user(user_id, update_data)

    def delete_user(self, user_id: str) -> bool:
        # Delete user from HDFS storage
        print(f"Deleting user {user_id} from HDFS...")
        return self.hdfs_client.delete_user(user_id)

    def get_hdfs_info(self) -> dict:
        # Get HDFS cluster information and file listing
        return self.hdfs_client.get_hdfs_info()


def display_hdfs_info():
    """
    Display HDFS cluster information and file structure
    """
    try:
        crud = UserCRUD()
        info = crud.get_hdfs_info()

        print("\n=== HDFS Cluster Information ===")
        print(f"Web UI: {info.get('web_ui', 'N/A')}")
        print(f"Base Path: {info.get('base_path', 'N/A')}")
        print(f"Status: {info.get('status', {}).get('type', 'N/A')}")

        # List files in HDFS directory
        files = crud.hdfs_client.list_hdfs_files()
        print(f"Files in HDFS: {files}")

    except Exception as e:
        print(f"Error getting HDFS info: {e}")


def main():
    """
    Main function providing CLI interface for HDFS CRUD operations
    """
    # Initialize HDFS database connection
    if not db.connect():
        print("Failed to connect to HDFS Database!")
        return

    try:
        # Initialize CRUD operations handler
        crud = UserCRUD()
    except Exception as e:
        print(f"Error initializing CRUD operations: {e}")
        return

    print("=== HDFS-based CRUD Application ===")
    print("Successfully connected to Hadoop HDFS!")
    display_hdfs_info()

    # Main application loop
    while True:
        print("\n=== HDFS CRUD Operations ===")
        print("1. Create User")
        print("2. Read All Users")
        print("3. Read User by ID")
        print("4. Update User")
        print("5. Delete User")
        print("6. Show HDFS Info")
        print("7. Exit")

        choice = input("Enter your choice (1-7): ").strip()

        if choice == '1':
            # CREATE OPERATION - Add new user
            try:
                print("\n--- Create New User ---")
                name = input("Enter name: ").strip()
                email = input("Enter email: ").strip()
                age = int(input("Enter age: ").strip())

                user_data = {
                    "name": name,
                    "email": email,
                    "age": age
                }
                user_id = crud.create_user(user_data)
                if user_id:
                    print(f"✓ User created successfully with ID: {user_id}")
                else:
                    print("✗ Failed to create user")
            except ValueError:
                print("✗ Please enter a valid age (number)!")
            except Exception as e:
                print(f"✗ Error creating user: {e}")

        elif choice == '2':
            # READ ALL OPERATION - Display all users
            print("\n--- All Users in HDFS ---")
            users = crud.get_all_users()
            if users:
                for user in users:
                    print(f"ID: {user.get('_id')}, Name: {user.get('name')}, "
                          f"Email: {user.get('email')}, Age: {user.get('age')}")
            else:
                print("No users found in HDFS")

        elif choice == '3':
            # READ BY ID OPERATION - Find specific user
            print("\n--- Find User by ID ---")
            user_id = input("Enter user ID: ").strip()
            user = crud.get_user_by_id(user_id)
            if user:
                print(f"✓ User found:")
                print(f"  ID: {user.get('_id')}")
                print(f"  Name: {user.get('name')}")
                print(f"  Email: {user.get('email')}")
                print(f"  Age: {user.get('age')}")
            else:
                print("✗ User not found")

        elif choice == '4':
            # UPDATE OPERATION - Modify user data
            print("\n--- Update User ---")
            user_id = input("Enter user ID to update: ").strip()
            field = input("Enter field to update (name/email/age): ").strip().lower()
            value = input("Enter new value: ").strip()

            try:
                if field == 'age':
                    value = int(value)

                if field in ['name', 'email', 'age']:
                    update_data = {field: value}
                    if crud.update_user(user_id, update_data):
                        print("✓ User updated successfully")
                    else:
                        print("✗ Failed to update user (user not found or update failed)")
                else:
                    print("✗ Invalid field! Use 'name', 'email', or 'age'")
            except ValueError:
                print("✗ Please enter a valid age (number)!")

        elif choice == '5':
            # DELETE OPERATION - Remove user
            print("\n--- Delete User ---")
            user_id = input("Enter user ID to delete: ").strip()
            if crud.delete_user(user_id):
                print("✓ User deleted successfully")
            else:
                print("✗ Failed to delete user (user not found or deletion failed)")

        elif choice == '6':
            # HDFS INFORMATION - Display cluster info
            display_hdfs_info()

        elif choice == '7':
            # EXIT OPERATION - Close application
            print("Exiting HDFS CRUD Application...")
            db.close()
            break

        else:
            print("✗ Invalid choice! Please enter a number between 1-7.")


if __name__ == "__main__":
    main()