"""
CRUD_Python_Module.py
Author:  Christian Drew
Course:  CS 499 Computer Science Capstone, Southern New Hampshire University
Date:    November 15, 2026 (Enhancement One)
         November 29, 2026 (Enhancement Two)
         November 29, 2026 (Enhancement Three)
         December 13, 2026 (Final polish, Module Seven)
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

Enhancement Three (Databases) changes:
    Weakness: the rescue filters search animal_type, breed, sex_upon_outcome,
    and age_upon_outcome_in_weeks, but those fields had no index. Every
    rescue query scanned all 10,000 documents (COLLSCAN). There was also
    only one login, aacuser, with read and write access, so anyone who could
    view the data could also change or delete it. Update and delete only
    checked that the arguments were dictionaries, so a broad query could
    still change or remove many records at once.

    1. ensure_rescue_index() adds one compound index on the fields the
       rescue queries actually use, in this order:
       animal_type, sex_upon_outcome, breed, age_upon_outcome_in_weeks.
       Equality fields come before the range field (age), so MongoDB can
       use the index for the whole query. Three separate single-field
       indexes would not match that query as well. The animal_id index
       from Enhancement Two is left in place. explain() is run with a
       collection scan ($natural hint) and with the new index so the
       before and after can be compared without dropping the index
       (course outcome 4, industry-standard database tools).
    2. AnimalShelter now connects as one of two logins, both read from
       environment variables. role="read" uses AAC_READ_USER and
       AAC_READ_PASS and is what the dashboard uses. role="admin" uses
       AAC_ADMIN_USER and AAC_ADMIN_PASS and is the only login allowed
       to create, update, or delete. Passwords are never stored in the
       source or written to the log (course outcome 5, security mindset
       and least privilege).
    3. create, update, and delete refuse to run on a read-only
       connection. Update and delete also require an animal_id in the
       query, and update only accepts a non-empty $set, so one call
       cannot change or remove thousands of records at once.

Final polish (Module Seven), from Prof. Sanford's feedback:
    1. Automated tests (E1 feedback). test_crud.py, in the same folder,
       tests the CRUD methods and the invalid inputs they must refuse. The
       database tests run against a separate test database (aac_test,
       collection animals_test) and clean up after themselves, so they
       never change the real aac.animals data. To make that possible the
       constructor now takes db_name and collection_name (defaults are
       still aac and animals).
    2. Automatic cache invalidation (E2 feedback). Before, the sorted list
       used by binary search went stale after a create, update, or delete
       until the dashboard was restarted. Now every successful write bumps
       a shared data version number and clears the cached list, so the
       next search re-sorts fresh data. A cache can also expire by age
       (cache_max_age, default 300 seconds) so changes made by another
       program are picked up without a restart. Rejected writes do not
       clear the cache, because nothing changed.
    3. Server-side authorization (E3 feedback). Prof. Sanford pointed
       out that application checks alone cannot stop someone who connects
       to MongoDB directly. This code always logs in with a named user
       from environment variables, so it keeps working with MongoDB
       authorization on. On December 13, 2026, I added an administrator
       login with the root role, turned authorization on, and restarted the
       MongoDB service. I verified it: an unauthenticated read and an
       insert by aac_read were rejected by the server (Unauthorized), while
       aac_read could still read and aac_admin could still make changes.
       There are now two layers: the software interlock in this class and
       the lockout on the server.
"""

import logging
import os
import time

from urllib.parse import quote_plus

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

    # Enhancement Three: two logins. "read" is for the dashboard. "admin"
    # is the only login that may create, update, or delete.
    ROLE_READ = "read"
    ROLE_ADMIN = "admin"

    # Final polish: how long a sorted cache may be reused before it is
    # rebuilt even if this program made no writes. Covers changes made by
    # another program (another notebook, mongosh, an import script).
    CACHE_MAX_AGE_SECONDS = 300

    # Final polish: one change counter shared by every AnimalShelter object
    # in this Python process. A write through ANY object (for example the
    # admin connection) makes the cache of every other object (for example
    # the dashboard's read connection) stale. Reading an int is O(1), so
    # checking it before each search costs almost nothing.
    _data_version = 0

    def __init__(self, username=None, password=None, role="read",
                 db_name="aac", collection_name="animals",
                 cache_max_age=CACHE_MAX_AGE_SECONDS):
        """Connect to MongoDB as a read-only user or an admin user.

        Logins are not stored in the code. If username and password are
        not passed in, they are read from environment variables:
            role="read"  -> AAC_READ_USER, AAC_READ_PASS
            role="admin" -> AAC_ADMIN_USER, AAC_ADMIN_PASS
        The password is never written to the log.

        db_name and collection_name default to the real data (aac.animals).
        The automated tests pass aac_test and animals_test instead so they
        never touch the real records.
        """
        if role not in (self.ROLE_READ, self.ROLE_ADMIN):
            logger.error("Invalid database role %r", role)
            raise ValueError("role must be 'read' or 'admin'")
        self.role = role

        if role == self.ROLE_READ:
            user_var, pass_var = "AAC_READ_USER", "AAC_READ_PASS"
        else:
            user_var, pass_var = "AAC_ADMIN_USER", "AAC_ADMIN_PASS"

        if username is None:
            username = os.environ.get(user_var)
        if password is None:
            password = os.environ.get(pass_var)
        if not username or not password:
            logger.error("%s and %s must both be set for role %s",
                         user_var, pass_var, role)
            raise ValueError(
                "%s and %s must both be set for role %s" % (user_var, pass_var, role))

        # Connection variables
        HOST = 'localhost'
        PORT = 27017
        DB = db_name
        COL = collection_name

        # quote_plus keeps a password with symbols from breaking the URI.
        # Users were created in the admin database.
        self.client = MongoClient(
            "mongodb://%s:%s@%s:%d/?authSource=admin"
            % (quote_plus(username), quote_plus(password), HOST, PORT),
            serverSelectionTimeoutMS=5000)  # fail in 5 s, not 30, if the server is down
        self.database = self.client[DB]
        self.collection = self.database[COL]
        self.username = username
        # Sorted cache for binary search (see get_sorted_animals)
        self.cache_max_age = cache_max_age
        self._sorted_animals = None
        self._sorted_version = None
        self._sorted_at = 0.0
        # Log the user, role, and target, never the password
        logger.info("Connected as %s (role %s) to %s.%s on %s:%d",
                    username, role, DB, COL, HOST, PORT)

    def _require_admin(self, action):
        """Block create, update, and delete on the read-only connection."""
        if self.role != self.ROLE_ADMIN:
            logger.warning("%s rejected: connected as read-only user %s",
                           action, self.username)
            return False
        return True

    def _require_animal_id(self, action, query):
        """Block a query that does not name one animal_id.

        update_many and delete_many would otherwise accept a broad query,
        such as a breed, and change or remove many records at once.
        """
        if not isinstance(query, dict):
            logger.warning("%s rejected: query must be a dictionary", action)
            return False
        animal_id = query.get("animal_id")
        if not isinstance(animal_id, str) or not animal_id.strip():
            logger.warning("%s rejected: query must include a non-empty animal_id",
                           action)
            return False
        return True

    # C in CRUD
    def create(self, data):
        """Insert one document. Returns True if it worked, otherwise False."""
        if not self._require_admin("Create"):
            return False
        if data is None or not isinstance(data, dict):
            logger.warning("Create rejected: data must be a dictionary")
            return False
        try:
            result = self.collection.insert_one(data)
            logger.info("Create inserted one document")
            if result.acknowledged:
                self._data_changed("Create", 1)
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
        """Update documents matching the query.

        Allowed only on the admin connection. The query must include
        animal_id, and new_values must be a non-empty {"$set": {...}}.
        Returns the number of documents modified.
        """
        if not self._require_admin("Update"):
            return 0
        if not self._require_animal_id("Update", query):
            return 0
        if (not isinstance(new_values, dict) or list(new_values.keys()) != ["$set"]
                or not isinstance(new_values.get("$set"), dict) or not new_values["$set"]):
            logger.warning("Update rejected: new_values must be a non-empty $set")
            return 0
        try:
            result = self.collection.update_many(query, new_values)
            logger.info("Update modified %d documents", result.modified_count)
            self._data_changed("Update", result.modified_count)
            return result.modified_count
        except PyMongoError as e:
            logger.error("Update failed: %s", e)
            return 0

    # D in CRUD
    def delete(self, query):
        """Delete documents matching the query.

        Allowed only on the admin connection. The query must include
        animal_id, so the whole collection or a whole breed cannot be
        deleted by accident. Returns the number of documents removed.
        """
        if not self._require_admin("Delete"):
            return 0
        if not self._require_animal_id("Delete", query):
            return 0
        try:
            result = self.collection.delete_many(query)
            logger.info("Delete removed %d documents", result.deleted_count)
            self._data_changed("Delete", result.deleted_count)
            return result.deleted_count
        except PyMongoError as e:
            logger.error("Delete failed: %s", e)
            return 0

    def close(self):
        """Close the MongoDB connection (Final polish: the tests close every
        connection they open instead of leaving sockets behind)."""
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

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

    # ----- Final polish: automatic cache invalidation ----------------------
    # The sorted list is like a pick list printed at the start of a shift.
    # It is fast to use, but if totes are added or pulled during the shift
    # the printout is wrong. So every successful write marks the printout
    # as out of date, and the next search prints a fresh one. The trade-off:
    # the next search after a write pays the O(n) read plus the O(n log n)
    # sort again, while searches with no writes in between stay O(log n).
    # MongoDB change streams could push changes from other programs, but
    # they need a replica set, which my local single server is not, so I
    # used the age limit for outside changes instead.

    def _data_changed(self, action, count):
        """Mark every sorted cache stale after a write that changed data.

        Called only when count > 0, so a rejected or no-op write keeps the
        cache. O(1): it bumps a counter and drops this object's list.
        """
        if not count:
            return
        AnimalShelter._data_version += 1
        self._sorted_animals = None
        logger.info("%s changed %d document(s); sorted cache invalidated "
                    "(data version %d)", action, count, AnimalShelter._data_version)

    @classmethod
    def data_version(cls):
        """Current shared data version. The dashboard compares it to the
        version its own cached views were built from."""
        return cls._data_version

    def invalidate_cache(self):
        """Drop the sorted cache by hand (for example after a bulk import)."""
        self._sorted_animals = None
        logger.info("Sorted cache invalidated by request")

    def cache_is_stale(self):
        """True if the sorted cache must be rebuilt before the next search.

        Stale means: never built, a write happened since it was built (the
        shared data version moved), or it is older than cache_max_age.
        """
        if self._sorted_animals is None:
            return True
        if self._sorted_version != AnimalShelter._data_version:
            return True
        if (self.cache_max_age is not None
                and time.monotonic() - self._sorted_at > self.cache_max_age):
            return True
        return False

    def get_sorted_animals(self, refresh=False):
        """Return every animal sorted by animal_id, rebuilding only when needed.

        The first call reads the collection, O(n), and sorts it,
        O(n log n). Later calls reuse the cached list, so each search only
        pays O(log n). The cache rebuilds itself automatically after a
        create, update, or delete (or when it is older than cache_max_age),
        so the dashboard no longer has to be restarted to see new data.
        Pass refresh=True to force a rebuild.
        """
        if refresh or self.cache_is_stale():
            self._sorted_animals = self.sort_by_animal_id(self.read({}))
            self._sorted_version = AnimalShelter._data_version
            self._sorted_at = time.monotonic()
            logger.info("Sorted %d animals by animal_id (data version %d)",
                        len(self._sorted_animals), self._sorted_version)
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


    # -----------------------------------------------------------------------
    # Enhancement Three: rescue-filter index and explain()
    # -----------------------------------------------------------------------
    # An index is the database's version of a sorted lookup. The rescue
    # buttons do not search one field. They ask for a dog of certain breeds,
    # a certain sex, and an age range. One compound index in that order lets
    # MongoDB walk straight to the matching records instead of reading all
    # 10,000. The age field is last because it is a range ($gte / $lte).
    # A range in the middle of an index stops MongoDB from using the fields
    # after it.

    RESCUE_INDEX_KEYS = [
        ("animal_type", 1),
        ("sex_upon_outcome", 1),
        ("breed", 1),
        ("age_upon_outcome_in_weeks", 1),
    ]

    def ensure_rescue_index(self):
        """Make sure the compound rescue-filter index exists.

        Checks the existing indexes first and only creates one if it is
        missing. Does not drop or change the animal_id index from
        Enhancement Two. Returns (index_name, created_now).
        """
        wanted = list(self.RESCUE_INDEX_KEYS)
        for name, info in self.collection.index_information().items():
            if info.get("key") == wanted:
                return name, False
        name = self.collection.create_index(wanted)
        logger.info("Created index %s on %s", name, wanted)
        return name, True

    def explain_query(self, query, use_index=True):
        """Ask MongoDB how it ran a query (explain with executionStats).

        use_index=False forces a collection scan with the {"$natural": 1}
        hint, so the "before index" plan can still be measured after the
        index exists. use_index=True lets the query planner choose.
        Returns the plan stages, the index name if one was used, documents
        examined, index keys examined, documents returned, and MongoDB's
        execution time in milliseconds.
        """
        if not isinstance(query, dict):
            logger.warning("Explain rejected: query must be a dictionary")
            return {}
        cursor = self.collection.find(query)
        if not use_index:
            cursor = cursor.hint([("$natural", 1)])
        plan = cursor.explain()
        planner = plan.get("queryPlanner", {})
        winning = planner.get("winningPlan", {})
        winning = winning.get("queryPlan", winning)

        stages = []
        index_name = None
        nodes = [winning]
        while nodes:
            node = nodes.pop(0)
            if not node:
                continue
            stages.append(node.get("stage", "?"))
            if node.get("indexName"):
                index_name = node.get("indexName")
            if node.get("inputStage"):
                nodes.append(node.get("inputStage"))
            nodes.extend(node.get("inputStages") or [])

        stats = plan.get("executionStats", {})
        return {
            "stages": " > ".join(stages),
            "index_name": index_name,
            "docs_examined": stats.get("totalDocsExamined"),
            "keys_examined": stats.get("totalKeysExamined"),
            "returned": stats.get("nReturned"),
            "mongo_ms": stats.get("executionTimeMillis"),
        }

    def compare_rescue_query(self, name, query):
        """Compare one rescue query with no index and with the rescue index.

        Counts the matches, then runs explain() both ways. Also times a
        full find both ways, averaged, because one query is fast. Creates
        the index if it is missing. Does not drop it afterward.
        """
        index_name, created = self.ensure_rescue_index()
        count = self.collection.count_documents(query)

        def avg_ms(use_index, repeats=30):
            start = time.perf_counter()
            for _ in range(repeats):
                cursor = self.collection.find(query)
                if not use_index:
                    cursor = cursor.hint([("$natural", 1)])
                list(cursor)
            return (time.perf_counter() - start) / repeats * 1000

        no_index = dict(self.explain_query(query, use_index=False),
                        avg_ms=round(avg_ms(False), 3))
        with_index = dict(self.explain_query(query, use_index=True),
                          avg_ms=round(avg_ms(True), 3))
        logger.info(
            "Rescue query %s: %d returned | no index %s, %s docs, %.3f ms | "
            "index %s (%s), %s keys, %s docs, %.3f ms",
            name, count,
            no_index.get("stages"), no_index.get("docs_examined"), no_index["avg_ms"],
            with_index.get("stages"), with_index.get("index_name"),
            with_index.get("keys_examined"), with_index.get("docs_examined"),
            with_index["avg_ms"])
        return {
            "name": name,
            "returned": count,
            "index_name": index_name,
            "index_created_now": created,
            "no_index": no_index,
            "with_index": with_index,
        }

    def write_permission_check(self, test_id="E3TEST000"):
        """Show what this login is allowed to do, then clean up.

        Tries to insert, update, and delete one test document that is not
        part of the AAC data. A read-only connection should refuse. An
        admin connection should succeed, and the test document is deleted
        afterward. Never logs a password.
        """
        doc = {"animal_id": test_id, "e3_permission_test": True}
        results = {"role": self.role, "username": self.username, "test_id": test_id}
        results["create"] = self.create(doc)
        results["update"] = self.update(
            {"animal_id": test_id}, {"$set": {"e3_permission_test": "updated"}})
        results["delete"] = self.delete({"animal_id": test_id})
        leftover = self.collection.count_documents({"animal_id": test_id})
        results["leftover"] = leftover
        if leftover:
            try:
                self.collection.delete_many({"animal_id": test_id})
                results["leftover"] = self.collection.count_documents(
                    {"animal_id": test_id})
            except PyMongoError as e:
                logger.error("Permission-test cleanup failed: %s", e)
        logger.info("Write permission check as %s (role %s): %s",
                    self.username, self.role, results)
        return results
