"""
test_crud.py
Author:  Christian Drew
Course:  CS 499 Computer Science Capstone, Southern New Hampshire University
Date:    December 13, 2026 (Final polish, Module Seven)
Artifact: CS 340 Grazioso Salvare animal shelter dashboard

Purpose:
    Automated tests for CRUD_Python_Module.py. Prof. Sanford's Milestone Two
    feedback asked for automated tests for database operations and invalid
    inputs, to go with the manual testing I had done by running the
    dashboard. These tests check the CRUD methods, the inputs they must
    refuse, the binary search, and the automatic cache invalidation.

Safety:
    The database tests use a separate test database and collection,
    aac_test.animals_test. They never write to the real aac.animals data.
    The only thing they do with aac.animals is count it (a read) before and
    after, to prove the real data did not change. The test collection is
    emptied before and after every test and dropped at the end. It is like
    testing a new PLC routine on a bench rack instead of the live line.

Logins:
    The same environment variables as the application: AAC_ADMIN_USER and
    AAC_ADMIN_PASS for the admin role, AAC_READ_USER and AAC_READ_PASS for
    the read-only role. No password is stored in this file or printed.
    With MongoDB authorization enabled, aac_admin needs readWrite on aac_test
    and aac_read needs read on aac_test (test database only).

How to run (from this folder):
    python -m unittest -v test_crud
"""

import os
import random
import time
import unittest
from unittest import mock

from CRUD_Python_Module import AnimalShelter

TEST_DB = "aac_test"
TEST_COL = "animals_test"
LIVE_DB, LIVE_COL = "aac", "animals"
# Hard stop: the tests must never point at the real collection.
assert (TEST_DB, TEST_COL) != (LIVE_DB, LIVE_COL)


def env_ready(role):
    """True if both login variables for the role are set (values not shown)."""
    names = (("AAC_READ_USER", "AAC_READ_PASS") if role == "read"
             else ("AAC_ADMIN_USER", "AAC_ADMIN_PASS"))
    return all(os.environ.get(n) for n in names)


def records(ids):
    """Build simple test records with the given animal_ids."""
    return [{"animal_id": i, "name": "Dog " + i, "breed": "Test Breed"} for i in ids]


# ---------------------------------------------------------------------------
# 1. Algorithm tests (no database needed)
# ---------------------------------------------------------------------------
class SearchAlgorithmTests(unittest.TestCase):
    """Binary search, linear search, and sorting on in-memory lists."""

    def setUp(self):
        # 10,000 IDs like the real collection, in shuffled order
        self.ids = ["A%06d" % n for n in range(100000, 110000)]
        shuffled = self.ids[:]
        random.Random(499).shuffle(shuffled)
        self.unsorted = records(shuffled)
        self.sorted = AnimalShelter.sort_by_animal_id(self.unsorted)

    def test_sort_orders_by_animal_id(self):
        got = [r["animal_id"] for r in self.sorted]
        self.assertEqual(got, sorted(self.ids))

    def test_sort_skips_records_without_id_and_keeps_input(self):
        data = records(["A000002", "A000001"]) + [{"name": "no id"}, {"animal_id": 7}]
        before = list(data)
        out = AnimalShelter.sort_by_animal_id(data)
        self.assertEqual([r["animal_id"] for r in out], ["A000001", "A000002"])
        self.assertEqual(data, before)   # caller's list not changed

    def test_binary_search_finds_every_id_in_at_most_14_checks(self):
        # O(log n): 2^14 = 16,384 >= 10,000
        for target in self.ids:
            result = AnimalShelter.binary_search(self.sorted, target)
            self.assertIsNotNone(result["record"], target)
            self.assertEqual(result["record"]["animal_id"], target)
            self.assertLessEqual(result["checks"], 14)

    def test_binary_search_missing_id_and_empty_list(self):
        missing = AnimalShelter.binary_search(self.sorted, "A500000")
        self.assertIsNone(missing["record"])
        self.assertEqual(missing["index"], -1)
        self.assertLessEqual(missing["checks"], 14)
        empty = AnimalShelter.binary_search([], "A100000")
        self.assertEqual((empty["record"], empty["checks"]), (None, 0))

    def test_binary_search_agrees_with_linear_search(self):
        rng = random.Random(7)
        for target in rng.sample(self.ids, 200) + ["A000000", "Z999999"]:
            b = AnimalShelter.binary_search(self.sorted, target)["record"]
            l = AnimalShelter.linear_search(self.unsorted, target)["record"]
            self.assertEqual(b, l)

    def test_linear_search_check_counts(self):
        first = self.unsorted[0]["animal_id"]
        self.assertEqual(AnimalShelter.linear_search(self.unsorted, first)["checks"], 1)
        self.assertEqual(AnimalShelter.linear_search(self.unsorted, "A500000")["checks"], 10000)

    def test_find_all_matches_returns_duplicates(self):
        data = AnimalShelter.sort_by_animal_id(
            records(["A000003", "A000001", "A000002", "A000002", "A000002"]))
        matches, checks = AnimalShelter.find_all_matches(data, "A000002")
        self.assertEqual(len(matches), 3)
        self.assertTrue(all(m["animal_id"] == "A000002" for m in matches))
        self.assertEqual(AnimalShelter.find_all_matches(data, "A999999")[0], [])


# ---------------------------------------------------------------------------
# 2. Constructor tests (no database needed)
# ---------------------------------------------------------------------------
class ConstructorTests(unittest.TestCase):

    def test_invalid_role_is_refused(self):
        with self.assertRaises(ValueError):
            AnimalShelter(role="root")

    def test_missing_login_variables_are_refused(self):
        # Fail-safe like an interlock: no permissive, no start.
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                AnimalShelter(role="read")
            with self.assertRaises(ValueError):
                AnimalShelter(role="admin")


# ---------------------------------------------------------------------------
# 3. Database tests (aac_test.animals_test only)
# ---------------------------------------------------------------------------
@unittest.skipUnless(env_ready("admin"), "AAC_ADMIN_USER / AAC_ADMIN_PASS not set")
class DatabaseTestBase(unittest.TestCase):
    """Shared setup: admin connection to the TEST collection only."""

    @classmethod
    def setUpClass(cls):
        cls.admin = AnimalShelter(role="admin", db_name=TEST_DB, collection_name=TEST_COL)
        try:
            cls.admin.client.admin.command("ping")
        except Exception as e:   # server down: skip instead of failing every test
            cls.admin.close()
            raise unittest.SkipTest("MongoDB not reachable: %s" % type(e).__name__)
        assert cls.admin.collection.full_name == "%s.%s" % (TEST_DB, TEST_COL)

    def setUp(self):
        self.admin.collection.delete_many({})
        self.admin.collection.insert_many(
            records(["T000003", "T000001", "T000002", "T000002"]))
        self.admin.invalidate_cache()

    def tearDown(self):
        self.admin.collection.delete_many({})

    @classmethod
    def tearDownClass(cls):
        try:
            cls.admin.database.drop_collection(TEST_COL)
        except Exception:
            cls.admin.collection.delete_many({})
        finally:
            cls.admin.close()

    def count(self):
        return self.admin.collection.count_documents({})


class DatabaseOperationTests(DatabaseTestBase):
    """Create, read, update, delete, and the inputs they must refuse."""

    def test_create_valid_document(self):
        self.assertTrue(self.admin.create({"animal_id": "T000009", "name": "Rex"}))
        self.assertEqual(len(self.admin.read({"animal_id": "T000009"})), 1)

    def test_create_rejects_invalid_data(self):
        for bad in (None, [], "animal", 42):
            self.assertFalse(self.admin.create(bad))
        self.assertEqual(self.count(), 4)

    def test_read_valid_and_invalid_queries(self):
        self.assertEqual(len(self.admin.read({"animal_id": "T000002"})), 2)
        self.assertEqual(len(self.admin.read(None)), 4)          # None means all
        self.assertEqual(self.admin.read("animal_id"), [])        # not a dict
        self.assertEqual(self.admin.read({"animal_id": "NOPE"}), [])

    def test_update_valid(self):
        n = self.admin.update({"animal_id": "T000001"}, {"$set": {"name": "Max"}})
        self.assertEqual(n, 1)
        self.assertEqual(self.admin.read({"animal_id": "T000001"})[0]["name"], "Max")

    def test_update_rejects_broad_or_bad_input(self):
        bad_calls = [
            ({}, {"$set": {"name": "X"}}),                        # empty query
            ({"breed": "Test Breed"}, {"$set": {"name": "X"}}),   # no animal_id
            ({"animal_id": ""}, {"$set": {"name": "X"}}),          # blank id
            ({"animal_id": {"$ne": None}}, {"$set": {"name": "X"}}),  # operator, not an id
            ("T000001", {"$set": {"name": "X"}}),                 # query not a dict
            ({"animal_id": "T000001"}, {"name": "X"}),            # no $set
            ({"animal_id": "T000001"}, {"$set": {}}),             # empty $set
            ({"animal_id": "T000001"}, {"$unset": {"name": ""}}),  # other operator
        ]
        for query, values in bad_calls:
            self.assertEqual(self.admin.update(query, values), 0, (query, values))
        self.assertEqual(self.count(), 4)
        self.assertEqual(len(self.admin.read({"name": "X"})), 0)

    def test_delete_valid_removes_all_copies_of_one_id(self):
        self.assertEqual(self.admin.delete({"animal_id": "T000002"}), 2)
        self.assertEqual(self.count(), 2)

    def test_delete_rejects_empty_or_broad_query(self):
        for bad in ({}, {"breed": "Test Breed"}, None, {"animal_id": {"$exists": True}}):
            self.assertEqual(self.admin.delete(bad), 0, bad)
        self.assertEqual(self.count(), 4)

    @unittest.skipUnless(env_ready("read"), "AAC_READ_USER / AAC_READ_PASS not set")
    def test_read_only_login_cannot_write(self):
        reader = AnimalShelter(role="read", db_name=TEST_DB, collection_name=TEST_COL)
        self.addCleanup(reader.close)
        self.assertEqual(len(reader.read({})), 4)
        self.assertFalse(reader.create({"animal_id": "T000010"}))
        self.assertEqual(reader.update({"animal_id": "T000001"}, {"$set": {"name": "X"}}), 0)
        self.assertEqual(reader.delete({"animal_id": "T000001"}), 0)
        self.assertEqual(self.count(), 4)


class CacheInvalidationTests(DatabaseTestBase):
    """Sorted cache rebuilds itself after writes (Prof. Sanford's E2 feedback)."""

    def test_cache_is_reused_when_nothing_changed(self):
        first = self.admin.get_sorted_animals()
        self.assertIs(self.admin.get_sorted_animals(), first)   # no re-sort
        self.assertFalse(self.admin.cache_is_stale())

    def test_create_invalidates_cache(self):
        self.admin.get_sorted_animals()
        self.assertTrue(self.admin.create({"animal_id": "T000005", "name": "New"}))
        self.assertTrue(self.admin.cache_is_stale())
        found = AnimalShelter.binary_search(self.admin.get_sorted_animals(), "T000005")
        self.assertIsNotNone(found["record"])

    def test_update_invalidates_cache(self):
        self.admin.get_sorted_animals()
        self.admin.update({"animal_id": "T000003"}, {"$set": {"name": "Renamed"}})
        rec = AnimalShelter.binary_search(self.admin.get_sorted_animals(), "T000003")["record"]
        self.assertEqual(rec["name"], "Renamed")

    def test_delete_invalidates_cache(self):
        self.admin.get_sorted_animals()
        self.admin.delete({"animal_id": "T000001"})
        found = AnimalShelter.binary_search(self.admin.get_sorted_animals(), "T000001")
        self.assertIsNone(found["record"])

    def test_rejected_write_keeps_cache(self):
        first = self.admin.get_sorted_animals()
        self.assertEqual(self.admin.delete({}), 0)
        self.assertFalse(self.admin.cache_is_stale())
        self.assertIs(self.admin.get_sorted_animals(), first)

    def test_write_through_one_object_invalidates_another(self):
        # Like the dashboard: one object searches, a different object writes.
        other = AnimalShelter(role="admin", db_name=TEST_DB, collection_name=TEST_COL)
        self.addCleanup(other.close)
        other.get_sorted_animals()
        self.admin.create({"animal_id": "T000006", "name": "Seen"})
        self.assertTrue(other.cache_is_stale())
        found = AnimalShelter.binary_search(other.get_sorted_animals(), "T000006")
        self.assertIsNotNone(found["record"])

    def test_cache_expires_by_age(self):
        # Covers changes made by another program, which bump no counter.
        self.admin.cache_max_age = 0.05
        try:
            self.admin.get_sorted_animals()
            self.admin.collection.insert_one({"animal_id": "T000007"})  # outside the class
            time.sleep(0.1)
            self.assertTrue(self.admin.cache_is_stale())
            found = AnimalShelter.binary_search(self.admin.get_sorted_animals(), "T000007")
            self.assertIsNotNone(found["record"])
        finally:
            self.admin.cache_max_age = AnimalShelter.CACHE_MAX_AGE_SECONDS


# ---------------------------------------------------------------------------
# 4. Proof the real data was not touched
# ---------------------------------------------------------------------------
LIVE_COUNT_BEFORE = None


def setUpModule():
    global LIVE_COUNT_BEFORE
    if env_ready("read"):
        try:
            with AnimalShelter(role="read") as live:   # default aac.animals, read-only
                LIVE_COUNT_BEFORE = live.collection.count_documents({})
        except Exception:
            LIVE_COUNT_BEFORE = None


@unittest.skipUnless(env_ready("read"), "AAC_READ_USER / AAC_READ_PASS not set")
class ZzLiveDataUnchangedTest(unittest.TestCase):
    """Runs last (classes run in name order). Read-only count of aac.animals."""

    def test_live_collection_count_unchanged(self):
        if LIVE_COUNT_BEFORE is None:
            self.skipTest("MongoDB not reachable for the live count")
        live = AnimalShelter(role="read")
        self.addCleanup(live.close)
        self.assertEqual(live.collection.count_documents({}), LIVE_COUNT_BEFORE)
        self.assertEqual(live.collection.count_documents({"animal_id": {"$regex": "^T0000"}}), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
