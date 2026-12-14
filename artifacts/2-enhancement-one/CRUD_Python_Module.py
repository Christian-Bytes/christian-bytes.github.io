"""
CRUD_Python_Module.py
Author:  Christian Drew
Course:  CS 499 Computer Science Capstone, Southern New Hampshire University
Date:    November 15, 2026
Artifact: CS 340 Grazioso Salvare animal shelter dashboard

Purpose:
    Provides create, read, update, and delete (CRUD) operations for the
    AAC "animals" collection in MongoDB. The dashboard notebook imports the
    AnimalShelter class from this file to read data.

Enhancement One (Software Design and Engineering) changes:
    1. Removed the hardcoded database password. The password is now read
       from the AAC_PASS environment variable, so the secret is no longer
       stored in the source code (course outcome 5, security mindset).
    2. Replaced print() error messages with Python's logging module. Errors
       and activity are written with a timestamp to crud.log so they can be
       reviewed later (course outcome 4, industry-standard tools).
    3. Added input validation messages, a file header, docstrings, and
       consistent comments so another developer can maintain the code.
"""

import logging
import os

from pymongo import MongoClient
from pymongo.errors import PyMongoError

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
# Writes to crud.log next to this file. Each line has the time, the level
# (INFO, WARNING, ERROR), and the message.
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crud.log")

logger = logging.getLogger("crud")
logger.setLevel(logging.INFO)
if not logger.handlers:  # avoid duplicate log lines when the notebook reloads
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.addHandler(file_handler)


class AnimalShelter(object):
    """CRUD operations for the animals collection in MongoDB."""

    def __init__(self, username='aacuser', password=None):
        """Connect to MongoDB.

        The password is not stored in the code. If one is not passed in,
        it is read from the AAC_PASS environment variable.
        """
        # Read the password from the AAC_PASS environment variable
        if password is None:
            password = os.environ.get("AAC_PASS")
        if not password:
            logger.error("AAC_PASS environment variable is not set")
            raise ValueError("AAC_PASS environment variable is not set")

        # Connection variables
        HOST = 'localhost'
        PORT = 27017
        DB = 'aac'
        COL = 'animals'

        # Initialize the connection (aacuser was created in the admin database)
        self.client = MongoClient('mongodb://%s:%s@%s:%d/?authSource=admin'
                                  % (username, password, HOST, PORT))
        self.database = self.client[DB]
        self.collection = self.database[COL]
        # Log the user and target, never the password
        logger.info("Connected as %s to %s.%s on %s:%d",
                    username, DB, COL, HOST, PORT)

    # C in CRUD
    def create(self, data):
        """Insert one document. Returns True if it worked, otherwise False."""
        if data is None or not isinstance(data, dict):
            logger.warning("Create rejected: data must be a dictionary")
            return False
        try:
            result = self.collection.insert_one(data)
            logger.info("Create inserted one document")
            return result.acknowledged
        except PyMongoError as e:
            logger.error("Insert failed: %s", e)
            return False

    # R in CRUD
    def read(self, query):
        """Find documents matching the query. Returns them as a list."""
        if query is None:
            query = {}
        if not isinstance(query, dict):
            logger.warning("Read rejected: query must be a dictionary")
            return []
        try:
            cursor = self.collection.find(query)  # find() returns a cursor
            results = list(cursor)                # convert the cursor to a list
            logger.info("Read returned %d documents", len(results))
            return results
        except PyMongoError as e:
            logger.error("Read failed: %s", e)
            return []

    # U in CRUD
    def update(self, query, new_values):
        """Update all documents matching the query.

        new_values uses an update operator, for example {"$set": {...}}.
        Returns the number of documents modified.
        """
        if not isinstance(query, dict) or not isinstance(new_values, dict) or not new_values:
            logger.warning("Update rejected: query and new_values must be non-empty dictionaries")
            return 0
        try:
            result = self.collection.update_many(query, new_values)
            logger.info("Update modified %d documents", result.modified_count)
            return result.modified_count
        except PyMongoError as e:
            logger.error("Update failed: %s", e)
            return 0

    # D in CRUD
    def delete(self, query):
        """Delete all documents matching the query.

        An empty query is blocked so the whole collection cannot be
        deleted by accident. Returns the number of documents removed.
        """
        if not isinstance(query, dict) or not query:
            logger.warning("Delete rejected: empty or invalid query")
            return 0
        try:
            result = self.collection.delete_many(query)
            logger.info("Delete removed %d documents", result.deleted_count)
            return result.deleted_count
        except PyMongoError as e:
            logger.error("Delete failed: %s", e)
            return 0
