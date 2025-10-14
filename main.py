from database import db
from pymongo.errors import PyMongoError
from bson import ObjectId
import json


class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return super().default(o)


class UserCRUD:
    def __init__(self):
        self.collection = db.get_collection('users')
        if self.collection is None:  # Check if collection is available
            raise Exception("Database collection not available!")

    # CREATE
    def create_user(self, user_data):
        try:
            result = self.collection.insert_one(user_data)
            print(f"User created with ID: {result.inserted_id}")
            return result.inserted_id
        except PyMongoError as e:
            print(f"Error creating user: {e}")
            return None

    # READ
    def get_all_users(self):
        try:
            users = list(self.collection.find())
            return json.loads(JSONEncoder().encode(users))
        except PyMongoError as e:
            print(f"Error fetching users: {e}")
            return []

    def get_user_by_id(self, user_id):
        try:
            user = self.collection.find_one({"_id": ObjectId(user_id)})
            if user:
                return json.loads(JSONEncoder().encode(user))
            return None
        except PyMongoError as e:
            print(f"Error fetching user: {e}")
            return None

    # UPDATE
    def update_user(self, user_id, update_data):
        try:
            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            if result.modified_count > 0:
                print(f"User {user_id} updated successfully")
                return True
            return False
        except PyMongoError as e:
            print(f"Error updating user: {e}")
            return False

    # DELETE
    def delete_user(self, user_id):
        try:
            result = self.collection.delete_one({"_id": ObjectId(user_id)})
            if result.deleted_count > 0:
                print(f"User {user_id} deleted successfully")
                return True
            return False
        except PyMongoError as e:
            print(f"Error deleting user: {e}")
            return False


def main():
    # Initialize database connection
    if not db.connect():
        print("Failed to connect to database!")
        return

    try:
        crud = UserCRUD()
    except Exception as e:
        print(f"Error initializing CRUD operations: {e}")
        return

    while True:
        print("\n=== MongoDB CRUD Operations ===")
        print("1. Create User")
        print("2. Read All Users")
        print("3. Read User by ID")
        print("4. Update User")
        print("5. Delete User")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ")

        if choice == '1':
            # CREATE
            try:
                name = input("Enter name: ")
                email = input("Enter email: ")
                age = int(input("Enter age: "))

                user_data = {
                    "name": name,
                    "email": email,
                    "age": age
                }
                user_id = crud.create_user(user_data)
                if user_id:
                    print(f"User created successfully with ID: {user_id}")
            except ValueError:
                print("Please enter a valid age (number)!")
            except Exception as e:
                print(f"Error creating user: {e}")

        elif choice == '2':
            # READ ALL
            users = crud.get_all_users()
            print("\nAll Users:")
            for user in users:
                print(user)

        elif choice == '3':
            # READ BY ID
            user_id = input("Enter user ID: ")
            user = crud.get_user_by_id(user_id)
            if user:
                print(f"User found: {user}")
            else:
                print("User not found")

        elif choice == '4':
            # UPDATE
            user_id = input("Enter user ID to update: ")
            field = input("Enter field to update (name/email/age): ")
            value = input("Enter new value: ")

            try:
                if field == 'age':
                    value = int(value)

                if field in ['name', 'email', 'age']:
                    update_data = {field: value}
                    if crud.update_user(user_id, update_data):
                        print("User updated successfully")
                    else:
                        print("Failed to update user")
                else:
                    print("Invalid field! Use 'name', 'email', or 'age'")
            except ValueError:
                print("Please enter a valid age (number)!")

        elif choice == '5':
            # DELETE
            user_id = input("Enter user ID to delete: ")
            if crud.delete_user(user_id):
                print("User deleted successfully")
            else:
                print("Failed to delete user")

        elif choice == '6':
            print("Exiting...")
            break
        else:
            print("Invalid choice! Please try again.")

    db.close()


if __name__ == "__main__":
    main()