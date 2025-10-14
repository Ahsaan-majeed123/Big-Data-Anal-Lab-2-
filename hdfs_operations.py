import os
import json
import pandas as pd
from hdfs import InsecureClient
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

load_dotenv()  # Load environment variables from .env file


class HDFSClient:
    """
    HDFS Client for handling CRUD operations on HDFS
    This class provides methods to create, read, update, and delete user data in HDFS
    """

    def __init__(self):
        # Initialize HDFS connection parameters from environment variables
        self.hdfs_host = os.getenv('HDFS_HOST', 'localhost')
        self.hdfs_port = os.getenv('HDFS_PORT', '9000')
        self.hdfs_web_port = os.getenv('HDFS_WEB_PORT', '9870')
        self.hdfs_user = os.getenv('HDFS_USER', 'root')
        self.base_path = os.getenv('HDFS_BASE_PATH', '/user/crud_data')

        # HDFS Web URL for browsing via browser
        self.web_url = f"http://{self.hdfs_host}:{self.hdfs_web_port}"

        # HDFS Service URL for API operations
        self.service_url = f"http://{self.hdfs_host}:{self.hdfs_port}"

        self.client = None
        self.users_file_path = f"{self.base_path}/users.json"  # Path to users data file

    def connect(self) -> bool:
        """
        Establish connection to HDFS
        Returns: True if connection successful, False otherwise
        """
        try:
            # Create insecure client connection to HDFS
            self.client = InsecureClient(self.service_url, user=self.hdfs_user)

            # Create base directory if it doesn't exist
            if not self.client.content(self.base_path, strict=False):
                self.client.makedirs(self.base_path)
                print(f"Created HDFS directory: {self.base_path}")

            # Initialize users file if it doesn't exist with empty array
            if not self.client.content(self.users_file_path, strict=False):
                self.client.write(self.users_file_path, data="[]", overwrite=True)
                print(f"Initialized users file: {self.users_file_path}")

            print(f"Connected to HDFS successfully! Web UI: {self.web_url}")
            return True

        except Exception as e:
            print(f"Error connecting to HDFS: {e}")
            return False

    def _read_users_data(self) -> List[Dict[str, Any]]:
        """
        Read all users data from HDFS file
        Returns: List of user dictionaries
        """
        try:
            with self.client.read(self.users_file_path) as reader:
                content = reader.read()
                if content.strip():
                    return json.loads(content)  # Parse JSON content to Python list
                return []  # Return empty list if file is empty
        except Exception as e:
            print(f"Error reading users data: {e}")
            return []  # Return empty list on error

    def _write_users_data(self, users_data: List[Dict[str, Any]]) -> bool:
        """
        Write users data to HDFS file
        Args:
            users_data: List of user dictionaries to write
        Returns: True if successful, False otherwise
        """
        try:
            json_data = json.dumps(users_data, indent=2)  # Convert to formatted JSON
            self.client.write(self.users_file_path, data=json_data, overwrite=True)
            return True
        except Exception as e:
            print(f"Error writing users data: {e}")
            return False

    def create_user(self, user_data: Dict[str, Any]) -> Optional[str]:
        """
        Create a new user in HDFS
        Args:
            user_data: Dictionary containing user information
        Returns: User ID if successful, None otherwise
        """
        try:
            users = self._read_users_data()

            # Generate unique ID using timestamp (in production, use UUID)
            import time
            user_id = str(int(time.time() * 1000))

            user_data['_id'] = user_id  # Add ID to user data
            users.append(user_data)  # Add new user to list

            if self._write_users_data(users):
                print(f"User created with ID: {user_id}")
                return user_id
            return None

        except Exception as e:
            print(f"Error creating user: {e}")
            return None

    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        Get all users from HDFS
        Returns: List of all user dictionaries
        """
        return self._read_users_data()  # Simply return all users data

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific user by ID
        Args:
            user_id: The ID of the user to retrieve
        Returns: User dictionary if found, None otherwise
        """
        users = self._read_users_data()
        # Search for user with matching ID
        for user in users:
            if user.get('_id') == user_id:
                return user
        return None  # Return None if user not found

    def update_user(self, user_id: str, update_data: Dict[str, Any]) -> bool:
        """
        Update a user's information
        Args:
            user_id: The ID of the user to update
            update_data: Dictionary containing fields to update
        Returns: True if successful, False otherwise
        """
        try:
            users = self._read_users_data()
            user_found = False

            # Find user and update their data
            for user in users:
                if user.get('_id') == user_id:
                    user.update(update_data)  # Update user fields
                    user_found = True
                    break

            if user_found:
                if self._write_users_data(users):
                    print(f"User {user_id} updated successfully")
                    return True

            return False  # Return False if user not found or write failed

        except Exception as e:
            print(f"Error updating user: {e}")
            return False

    def delete_user(self, user_id: str) -> bool:
        """
        Delete a user from HDFS
        Args:
            user_id: The ID of the user to delete
        Returns: True if successful, False otherwise
        """
        try:
            users = self._read_users_data()
            initial_count = len(users)

            # Filter out the user to delete using list comprehension
            users = [user for user in users if user.get('_id') != user_id]

            # Check if user was actually removed
            if len(users) < initial_count:
                if self._write_users_data(users):
                    print(f"User {user_id} deleted successfully")
                    return True

            return False  # Return False if user not found

        except Exception as e:
            print(f"Error deleting user: {e}")
            return False

    def list_hdfs_files(self) -> List[str]:
        """
        List all files in the base HDFS directory
        Returns: List of file paths
        """
        try:
            return self.client.list(self.base_path)  # Get directory listing
        except Exception as e:
            print(f"Error listing HDFS files: {e}")
            return []  # Return empty list on error

    def get_hdfs_info(self) -> Dict[str, Any]:
        """
        Get HDFS cluster information
        Returns: Dictionary with HDFS information
        """
        try:
            status = self.client.status(self.base_path)  # Get HDFS status
            return {
                'web_ui': self.web_url,      # HDFS web interface URL
                'base_path': self.base_path, # Base path for data storage
                'status': status             # HDFS status information
            }
        except Exception as e:
            print(f"Error getting HDFS info: {e}")
            return {}  # Return empty dict on error


# Global HDFS client instance for application-wide use
hdfs_client = HDFSClient()