import os
from hdfs_operations import hdfs_client
from dotenv import load_dotenv

load_dotenv()


class Database:
    """
    Database class for HDFS operations
    Replaces MongoDB with HDFS for data storage
    """

    def __init__(self):
        self.hdfs_client = hdfs_client
        self.connected = False

    def connect(self) -> bool:
        """
        Connect to HDFS and initialize required directories
        Returns: True if connection successful, False otherwise
        """
        try:
            self.connected = self.hdfs_client.connect()
            if self.connected:
                print("HDFS Database connection established successfully!")
            return self.connected
        except Exception as e:
            print(f"Error connecting to HDFS Database: {e}")
            return False

    def close(self):
        """
        Close HDFS connection (HDFS client doesn't typically need explicit closing)
        """
        print("HDFS Database connection closed.")
        # HDFS client doesn't typically need explicit connection closing

    def get_collection(self, collection_name: str):
        """
        Get a collection (conceptually similar to MongoDB)
        In HDFS, this represents a file path
        Args:
            collection_name: Name of the collection (file in HDFS)
        Returns: HDFS client instance
        """
        if not self.connected:
            print("HDFS Database not connected!")
            return None

        # In HDFS, we use the same client for all operations
        # The collection name determines the file path
        return self.hdfs_client

    def get_hdfs_info(self) -> dict:
        """
        Get HDFS cluster information
        Returns: Dictionary with HDFS information
        """
        if self.connected:
            return self.hdfs_client.get_hdfs_info()
        return {}


# Global database instance
db = Database()