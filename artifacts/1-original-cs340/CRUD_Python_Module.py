# CS 499 ePortfolio note: the original hardcoded database password was removed from this published copy. The rest of the file is unchanged from CS 340.
# CRUD Python Module for the AAC animals collection

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AnimalShelter(object):
    """ CRUD operations for Animal collection in MongoDB """

    def __init__(self, username='aacuser', password='REDACTED'):  # CS 499 ePortfolio note: the original hardcoded database password was removed from this published copy. The rest of the file is unchanged from CS 340.
        # Connection Variables
        HOST = 'localhost'
        PORT = 27017
        DB = 'aac'
        COL = 'animals'

        # Initialize Connection (aacuser was created in the admin database)
        self.client = MongoClient('mongodb://%s:%s@%s:%d/?authSource=admin'
                                  % (username, password, HOST, PORT))
        self.database = self.client['%s' % (DB)]
        self.collection = self.database['%s' % (COL)]

    # C in CRUD: insert one document, return True if it worked, else False
    def create(self, data):
        if data is None or not isinstance(data, dict):
            return False
        try:
            result = self.collection.insert_one(data)  # data should be a dictionary
            return result.acknowledged
        except PyMongoError as e:
            print("Insert failed:", e)
            return False

    # R in CRUD: find documents matching the query, return them as a list
    def read(self, query):
        if query is None:
            query = {}
        try:
            cursor = self.collection.find(query)  # find() returns a cursor
            return list(cursor)                    # convert the cursor to a list
        except PyMongoError as e:
            print("Read failed:", e)
            return []
        
        # Update for mod 5 project
        
            # update matching documents, return modified
    def update(self, query, new_values):
        if not isinstance(query, dict) or not isinstance(new_values, dict) or not new_values:
            return 0
        try:
            result = self.collection.update_many(query, new_values)  # new_values like {"$set": {...}}
            return result.modified_count
        except PyMongoError as e:
            print("Update failed:", e)
            return 0

    # D in CRUD: delete matching documents, return how many were removed
    def delete(self, query):
        if not isinstance(query, dict) or not query:  # block empty query 
            return 0
        try:
            result = self.collection.delete_many(query)
            return result.deleted_count
        except PyMongoError as e:
            print("Delete failed:", e)
            return 0
        