"""
CRUD_Python_Module.py
Author:  Christian Drew
Course:  CS 499 Computer Science Capstone, Southern New Hampshire University
Date:    November 15, 2026 (Enhancement One)
         November 29, 2026 (Enhancement Two)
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

Enhancement Two (Algorithms and Data Structures) changes:
    Weakness: the dashboard found an animal by ID with the data table's
    built-in column filter. That filter checks every row one at a time, a
    linear search, O(n). With 10,000 animals a lookup can take 10,000 checks.

    1. sort_by_animal_id() sorts the records by animal_id ONE time,
       O(n log n). The sorted list is cached (get_sorted_animals) so the cost
       is paid once, not on every search.
    2. binary_search() is my own binary search, written from my pseudocode.
       It checks the middle record, decides which half the ID must be in,
       and throws the other half away, O(log n). For 10,000 records that is
       at most 14 checks instead of up to 10,000.
    3. linear_search() is kept as the baseline. It works like the old
       column filter so the two can be compared fairly.
    4. find_all_matches() handles animals that appear more than once (an
       animal can have more than one outcome record in the AAC data).
    5. compare_searches() times four ways of finding the same animal_id:
       Python linear search, Python binary search, MongoDB with no index
       (collection scan), and MongoDB with an animal_id index (index scan).
       It also counts checks and reads MongoDB's explain() output, so the
       comparison is not based on stopwatch time alone (course outcome 3,
       managing trade-offs between algorithms and tools).
"""

import logging
import os
import time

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

    # -----------------------------------------------------------------------
    # Enhancement Two: searching by animal_id
    # -----------------------------------------------------------------------
    # Think of a conveyor line with 10,000 totes in order by tote number. A
    # linear search walks the line and reads every label until it finds the
    # right one. A binary search goes to the middle tote, reads the label,
    # and knows right away which half of the line the tote must be in. Each
    # check cuts the line in half, so 10,000 -> 5,000 -> 2,500 ... -> 1 takes
    # about 14 checks. The catch is that the line has to be in order first.
    #
    # About the data: animal_id values are strings like "A746874". They are
    # all the same length ("A" plus 6 digits), so sorting them as text gives
    # the same order as sorting by the number. The 10,000 records hold 9,860
    # different animal_ids: 138 animals show up more than once (up to 3
    # times) because the same animal had more than one outcome. So
    # binary_search() returns one match, and find_all_matches() collects
    # the neighbors that share the same ID.

    @staticmethod
    def sort_by_animal_id(records):
        """Return a new list of records sorted by animal_id.

        Time complexity: O(n log n). Python's sort (Timsort) is used because
        sorting is not the part being improved, and a tested library sort is
        safer than writing my own. The decision that matters is WHEN to sort:
        once, up front, and then reuse the sorted list for many searches.
        Sorting before every search would cost O(n log n) each time, which is
        worse than just doing a linear search.

        Records without a text animal_id cannot be found by ID, so they are
        left out of the sorted list (and the number skipped is logged).
        """
        usable = [r for r in records if isinstance(r.get("animal_id"), str)]
        skipped = len(records) - len(usable)
        if skipped:
            logger.warning("sort_by_animal_id skipped %d records with no animal_id", skipped)
        # sorted() makes a new list, so the caller's list is not changed
        return sorted(usable, key=lambda r: r["animal_id"])

    def get_sorted_animals(self, refresh=False):
        """Return every animal sorted by animal_id, sorting only once.

        The first call reads the collection and sorts it, O(n log n). Later
        calls reuse the cached list, so each search only pays O(log n).
        Pass refresh=True after the data changes so the cache is rebuilt.
        """
        if refresh or getattr(self, "_sorted_animals", None) is None:
            self._sorted_animals = self.sort_by_animal_id(self.read({}))
            logger.info("Sorted %d animals by animal_id", len(self._sorted_animals))
        return self._sorted_animals

    @staticmethod
    def linear_search(animals, target_id):
        """Baseline search: check each record in order until the ID matches.

        Time complexity: O(n). Best case is 1 check (first record), worst
        case is n checks (last record or not there at all). This is how the
        table's built-in column filter behaves, so it is the "before".
        Returns a dict with the record (or None), its index, and the number
        of checks made.
        """
        checks = 0
        for index, animal in enumerate(animals):
            checks += 1
            if animal.get("animal_id") == target_id:
                return {"record": animal, "index": index, "checks": checks}
        return {"record": None, "index": -1, "checks": checks}

    @staticmethod
    def binary_search(animals_sorted, target_id):
        """My binary search, following my pseudocode step for step.

        animals_sorted MUST already be sorted by animal_id (see
        sort_by_animal_id). In my pseudocode the first step is "SORT animals
        by animal_id". I moved that step out of this function on purpose so
        the sort happens once instead of on every search.

        Time complexity: O(log n). Every check removes half of what is left,
        so 10,000 records need at most 14 checks (2^14 = 16,384).
        One "check" here means reading one middle record's animal_id.

        Python's bisect module does the same job, but I wrote the loop myself
        so the algorithm and the number of checks are visible.

        Returns a dict with the record (or None if not found), its index in
        the sorted list (or -1), and the number of checks made.
        """
        low = 0
        high = len(animals_sorted) - 1
        checks = 0

        while low <= high:
            middle = (low + high) // 2              # go to the middle of what is left
            middle_id = animals_sorted[middle]["animal_id"]
            checks += 1

            if middle_id == target_id:              # found it
                return {"record": animals_sorted[middle], "index": middle, "checks": checks}
            elif target_id < middle_id:             # ID is in the left half
                high = middle - 1
            else:                                   # ID is in the right half
                low = middle + 1

        # low passed high: every place the ID could be has been ruled out
        return {"record": None, "index": -1, "checks": checks}

    @classmethod
    def find_all_matches(cls, animals_sorted, target_id):
        """Return every record with target_id, plus the number of checks.

        Uses binary_search() to land on one match, O(log n), then looks at
        the records right next to it. Because the list is sorted, any other
        record with the same ID has to be beside it. Total cost is
        O(log n + k), where k is the number of matches (up to 3 in this data).
        """
        result = cls.binary_search(animals_sorted, target_id)
        checks = result["checks"]
        if result["record"] is None:
            return [], checks

        first = last = result["index"]
        while first > 0 and animals_sorted[first - 1]["animal_id"] == target_id:
            first -= 1
            checks += 1
        while last < len(animals_sorted) - 1 and animals_sorted[last + 1]["animal_id"] == target_id:
            last += 1
            checks += 1
        return animals_sorted[first:last + 1], checks

    # ----- MongoDB side of the comparison ----------------------------------
    # Prof. Sanford asked me to compare my binary search with MongoDB's own
    # search and indexes. An index is a sorted structure (a B-tree) that
    # MongoDB keeps for a field, so it is the database's version of "keep
    # the line in order and cut it in half".

    def ensure_animal_id_index(self):
        """Make sure an ascending index on animal_id exists.

        Checks the existing indexes first and only creates one if it is
        missing. The index is NOT unique, because 138 animal_ids appear more
        than once in this data. Returns (index_name, created_now).
        """
        for name, info in self.collection.index_information().items():
            if info.get("key") == [("animal_id", 1)]:
                return name, False
        name = self.collection.create_index([("animal_id", 1)])
        logger.info("Created index %s on animal_id", name)
        return name, True

    def mongo_find_by_id(self, target_id, use_index=True):
        """Find one animal by animal_id in MongoDB.

        use_index=False forces a collection scan with the {"$natural": 1}
        hint, so the "no index" timing can still be measured after the index
        exists (no need to drop it). use_index=True lets MongoDB's query
        planner choose, which picks the animal_id index when it exists.
        """
        if use_index:
            return self.collection.find_one({"animal_id": target_id})
        return self.collection.find_one({"animal_id": target_id}, hint=[("$natural", 1)])

    def explain_find_by_id(self, target_id, use_index=True):
        """Ask MongoDB how it ran the lookup (explain with executionStats).

        Returns the plan stages (for example "LIMIT > COLLSCAN" with no
        index, or "EXPRESS_IXSCAN", MongoDB 8's fast path for an exact match
        on an indexed field), documents examined, index keys examined,
        and MongoDB's own execution time in milliseconds.
        """
        cursor = self.collection.find({"animal_id": target_id}).limit(1)
        if not use_index:
            cursor = cursor.hint([("$natural", 1)])
        plan = cursor.explain()
        winning = plan.get("queryPlanner", {}).get("winningPlan", {})
        winning = winning.get("queryPlan", winning)   # newer servers nest the plan
        stages = []
        while winning:
            stages.append(winning.get("stage", "?"))
            winning = winning.get("inputStage")
        stats = plan.get("executionStats", {})
        return {
            "stages": " > ".join(stages),
            "docs_examined": stats.get("totalDocsExamined"),
            "keys_examined": stats.get("totalKeysExamined"),
            "returned": stats.get("nReturned"),
            "mongo_ms": stats.get("executionTimeMillis"),
        }

    def compare_searches(self, target_id, animals=None, animals_sorted=None,
                         python_repeats=1000, mongo_repeats=100):
        """Time four ways of finding the same animal_id and count the work.

        1. Python linear search on the records in the order MongoDB returned
           them (the "before").
        2. Python binary search on the sorted list (the enhancement).
        3. MongoDB find with no index (forced collection scan, COLLSCAN).
        4. MongoDB find using the animal_id index (IXSCAN).

        Each lookup is repeated many times and the average is reported in
        microseconds, because one lookup is too fast to time reliably.
        Wall-clock time depends on the computer, so the number of checks and
        MongoDB's documents/keys examined are reported too; those do not
        change from run to run. Note: MongoDB times include the trip to the
        database server and back, while the Python searches work on data
        already loaded in memory.
        """
        if animals is None:
            animals = self.read({})
        if animals_sorted is None:
            animals_sorted = self.sort_by_animal_id(animals)

        def avg_microseconds(func, repeats):
            start = time.perf_counter()
            for _ in range(repeats):
                func()
            return (time.perf_counter() - start) / repeats * 1_000_000

        linear = self.linear_search(animals, target_id)
        binary = self.binary_search(animals_sorted, target_id)
        index_name, created = self.ensure_animal_id_index()

        results = {
            "target_id": target_id,
            "records": len(animals),
            "found": binary["record"] is not None,
            "index_name": index_name,
            "index_created_now": created,
            "linear": {
                "checks": linear["checks"],
                "avg_us": avg_microseconds(lambda: self.linear_search(animals, target_id),
                                           python_repeats),
                "big_o": "O(n)",
            },
            "binary": {
                "checks": binary["checks"],
                "avg_us": avg_microseconds(lambda: self.binary_search(animals_sorted, target_id),
                                           python_repeats),
                "big_o": "O(log n)",
            },
            "mongo_no_index": dict(
                self.explain_find_by_id(target_id, use_index=False),
                avg_us=avg_microseconds(lambda: self.mongo_find_by_id(target_id, use_index=False),
                                        mongo_repeats),
                big_o="O(n)"),
            "mongo_index": dict(
                self.explain_find_by_id(target_id, use_index=True),
                avg_us=avg_microseconds(lambda: self.mongo_find_by_id(target_id, use_index=True),
                                        mongo_repeats),
                big_o="O(log n)"),
        }
        logger.info("Search comparison for %s (found=%s, %d records): "
                    "linear %d checks %.1f us | binary %d checks %.1f us | "
                    "Mongo no index %s, %s docs, %.1f us | Mongo index %s, %s keys, %s docs, %.1f us",
                    target_id, results["found"], len(animals),
                    results["linear"]["checks"], results["linear"]["avg_us"],
                    results["binary"]["checks"], results["binary"]["avg_us"],
                    results["mongo_no_index"]["stages"], results["mongo_no_index"]["docs_examined"],
                    results["mongo_no_index"]["avg_us"],
                    results["mongo_index"]["stages"], results["mongo_index"]["keys_examined"],
                    results["mongo_index"]["docs_examined"], results["mongo_index"]["avg_us"])
        return results

    @staticmethod
    def time_sort(animals, repeats=20):
        """Average time in milliseconds to sort the records by animal_id once.

        This is the one-time O(n log n) cost that binary search depends on.
        """
        start = time.perf_counter()
        for _ in range(repeats):
            AnimalShelter.sort_by_animal_id(animals)
        return (time.perf_counter() - start) / repeats * 1000
