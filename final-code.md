---
layout: page
title: Final Code and Tests
permalink: /final-code/
---

**Christian Drew** · CS 499 Computer Science Capstone · Southern New Hampshire University

This is the finished Grazioso Salvare dashboard. It carries all three enhancements plus the final polish from Professor Sanford's feedback: automated tests and automatic cache invalidation. Every file has a header with my name, the date, and a list of changes, and the comments explain the Big O and security reasoning behind each decision.

| File | What it is | View | Download |
|---|---|---|---|
| CRUD_Python_Module.py | `AnimalShelter` class: CRUD, read/admin roles, binary search, indexes, cache invalidation | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/5-final/CRUD_Python_Module.py) | [Download](/artifacts/5-final/CRUD_Python_Module.py) |
| ProjectTwoDashboard.ipynb | Dash dashboard with rescue filters, Animal ID search, comparison panels, and automatic view refresh | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/5-final/ProjectTwoDashboard.ipynb) | [Download](/artifacts/5-final/ProjectTwoDashboard.ipynb) |
| test_crud.py | 25 automated unittest tests | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/5-final/test_crud.py) | [Download](/artifacts/5-final/test_crud.py) |
| test_results.txt | Output of the test run on December 13, 2026 | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/5-final/test_results.txt) | [Download](/artifacts/5-final/test_results.txt) |
| README.txt | How to set up and run the code and tests | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/5-final/README.txt) | [Download](/artifacts/5-final/README.txt) |

**Zip:** [CS499_Final_Code_and_Tests_Christian_Drew.zip](/downloads/CS499_Final_Code_and_Tests_Christian_Drew.zip)

## Automated Tests

Professor Sanford's Milestone Two feedback asked for automated tests for database operations and invalid inputs. I wrote `test_crud.py` with Python's built-in `unittest` module. The database tests run against a separate test database, `aac_test.animals_test`, and empty it before and after every test, so they never change the real `aac.animals` data. It is like testing a new PLC routine on a bench rack instead of the live line. The last test reads the real collection's count and confirms it did not change.

| Test group | Tests | What it proves |
|---|---|---|
| Search algorithms (no database) | 7 | Sorting is correct, binary search finds all 10,000 IDs in 14 checks or fewer, agrees with linear search, handles missing IDs, an empty list, and duplicate IDs |
| Constructor | 2 | An invalid role is refused, and missing login variables stop the connection (fail-safe) |
| Database operations | 8 | Create, read, update, and delete work, and each refuses bad input: non-dictionary data, empty or breed-only queries, operators in place of an ID, updates without `$set`, and any write from the read-only login |
| Cache invalidation | 7 | The cache is reused when nothing changed, rebuilds after create, update, and delete, survives a rejected write, updates across two connections, and expires by age |
| Real data unchanged | 1 | The real collection has the same count after the run and no test documents |

**Result:** all 25 tests passed on my laptop (Python 3.12.10, pymongo 4.19.0, local MongoDB 8.2) on December 13, 2026. Full output: [test_results.txt](/artifacts/5-final/test_results.txt).

To run them: set the four login environment variables, open a terminal in the folder, and run `python -m unittest -v test_crud`.

## Automatic Cache Invalidation

Professor Sanford's Milestone Three feedback suggested refreshing the binary search cache automatically after the database changes, so search results stay accurate without restarting the dashboard.

```python
def _data_changed(self, action, count):
    """Mark every sorted cache stale after a write that changed data. O(1)."""
    if not count:
        return                       # rejected or no-op write: keep the cache
    AnimalShelter._data_version += 1  # shared by every AnimalShelter in this process
    self._sorted_animals = None
```

The sorted list is like a pick list printed at the start of a shift. It is fast to use, but if totes are added or pulled during the shift, the printout is wrong. Now every successful write marks the printout as out of date, and the next search prints a fresh one. A list older than 300 seconds is also rebuilt, which catches changes made by another program. The dashboard checks the same version number before each search and rebuilds its views when it moves.

## Security Status

- No passwords are stored in any file on this site. The four logins come from environment variables.
- The dashboard uses the read-only login, and the class refuses writes on it.
- MongoDB authorization is enabled on my local server as of December 13, 2026. The server rejects unauthenticated connections, and it rejects inserts from the read-only login, so least privilege is enforced by the database itself. The 25 tests above passed with authorization on. Details are on the [Databases](/databases/) page.
