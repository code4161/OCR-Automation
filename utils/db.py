# db.py
from pymongo import MongoClient

class DBConnection:
    def __init__(self, mongo_uri: str, db_name: str, collection_name: str):
        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]  # Database name from env
        self.collection = self.db[collection_name]  # Collection name from env

    def insert_data(self, data: dict):
        """
        Insert extracted data into MongoDB.
        :param data: A dictionary containing the extracted data to be inserted.
        """
        try:
            # Insert the document into the collection
            self.collection.insert_one(data)
            print("Data successfully inserted into MongoDB.")
        except Exception as e:
            print(f"Error inserting data: {e}")
            raise

    def get_collection(self):
        """Get the MongoDB collection."""
        return self.collection
