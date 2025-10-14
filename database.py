import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


class Database:
    def __init__(self):
        self.uri = os.getenv('MONGO_URI')
        self.db_name = os.getenv('MONGO_DB_NAME')
        self.username = os.getenv('MONGO_USERNAME')
        self.password = os.getenv('MONGO_PASSWORD')
        self.client = None
        self.db = None

    def connect(self):
        try:
            # If username and password are provided, use authenticated connection
            if self.username and self.password:
                self.client = MongoClient(
                    self.uri,
                    username=self.username,
                    password=self.password,
                    authSource='admin'
                )
            else:
                self.client = MongoClient(self.uri)

            self.db = self.client[self.db_name]

            # Test the connection
            self.client.admin.command('ping')
            print("Connected to MongoDB successfully!")
            return True
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            return False

    def close(self):
        if self.client:
            self.client.close()

    def get_collection(self, collection_name):
        if self.db is not None:
            return self.db[collection_name]
        print("Database not connected!")
        return None


# Global database instance
db = Database()