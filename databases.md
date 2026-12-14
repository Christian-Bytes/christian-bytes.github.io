---
layout: page
title: Databases
permalink: /databases/
---

**Christian Drew** · CS 499 Computer Science Capstone · Southern New Hampshire University

<div class="glance" markdown="1">
**Artifact:** Grazioso Salvare animal shelter dashboard (Python, Dash, MongoDB 8.2)  
**First created:** CS 340 Client/Server Development, in an earlier term  
**Enhanced:** CS 499, Enhancement Three, submitted as Milestone Four (November 29, 2026), polished for the final ePortfolio (December 13, 2026)  
**Course outcomes shown:** 4 (well-founded tools and techniques), fully met; 5 (security mindset), fully met, now that MongoDB authorization is enabled on the server and enforces the read-only and admin roles; also supports 2 (communication)
</div>

## Summary

Every rescue filter scanned all 10,000 documents, and the dashboard used one login that could read, change, or delete anything. I designed one compound index around how the rescue queries search, proved the change with `explain()` (10,000 documents examined down to 17, 5, and 4), split the login into a read-only user for the dashboard and an admin user for changes, and made update and delete require a specific animal ID.

## View the Code

Each enhancement built on the one before it, so the "before" for this page is the Enhancement Two code. That makes the diff show only the database changes. The true CS 340 original is also linked. (Its hardcoded password was removed before publishing.)

| Version | CRUD module | Dashboard notebook |
|---|---|---|
| Original (CS 340) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/CRUD_Python_Module.py) · [Download](/artifacts/1-original-cs340/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) · [Download](/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) |
| Starting point: Enhancement Two | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/3-enhancement-two/CRUD_Python_Module.py) · [Download](/artifacts/3-enhancement-two/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/3-enhancement-two/ProjectTwoDashboard.ipynb) · [Download](/artifacts/3-enhancement-two/ProjectTwoDashboard.ipynb) |
| Enhancement Three | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/4-enhancement-three/CRUD_Python_Module.py) · [Download](/artifacts/4-enhancement-three/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/4-enhancement-three/ProjectTwoDashboard.ipynb) · [Download](/artifacts/4-enhancement-three/ProjectTwoDashboard.ipynb) |

- Zip: [Enhancement Three code](/downloads/CS499_Enhancement_Three_Databases_Christian_Drew.zip)
- Narrative as a Word document: [CS499_Milestone4_Narrative_Christian_Drew.docx](/narratives/CS499_Milestone4_Narrative_Christian_Drew.docx)

### Key Code: Index Design and Write Guards

```python
# Equality fields first, the range field (age) last, following MongoDB's ESR guideline
RESCUE_INDEX_KEYS = [
    ("animal_type", 1),
    ("sex_upon_outcome", 1),
    ("breed", 1),
    ("age_upon_outcome_in_weeks", 1),
]

def update(self, query, new_values):
    if not self._require_admin("Update"):          # read-only login cannot write
        return 0
    if not self._require_animal_id("Update", query):  # no broad queries
        return 0
    ...
```

## Narrative

### The Artifact

The artifact is the same Grazioso Salvare dashboard I used for Enhancements One and Two. I first built it in Codio during CS 340 Client/Server Development and have been improving it locally during CS 499. `CRUD_Python_Module.py` holds the `AnimalShelter` class that talks to a MongoDB collection of 10,000 Austin Animal Center records, and `ProjectTwoDashboard.ipynb` is the Dash dashboard where users filter dogs by rescue type (Water, Mountain or Wilderness, and Disaster or Individual Tracking). I started this enhancement from the Enhancement Two code, which already had a non-unique index on `animal_id`.

### Why I Included It

The database side had two clear weaknesses. The first was speed. The rescue filters search `animal_type`, `breed`, `sex_upon_outcome`, and `age_upon_outcome_in_weeks` together, and none of those fields had an index, so every rescue query was a collection scan (COLLSCAN) that read all 10,000 documents. The second was access. There was only one login, `aacuser`, with readWrite on the `aac` database, so staff who only needed to view data were using an account that could also update or delete records. Update and delete only checked that their arguments were dictionaries, so a broad query could still change or remove many records at once.

### How the Enhancement Improved It

For speed, I built one compound index instead of three separate indexes, because the rescue query uses all of those fields together. The keys are in this order: `animal_type`, `sex_upon_outcome`, `breed`, and `age_upon_outcome_in_weeks`. MongoDB says the order of the fields in a compound index is very important and recommends the ESR (Equality, Sort, Range) guideline (MongoDB, n.d.-c). Animal type, sex, and breed are equality matches, so they come first, and age is a range, so it comes last. I included `animal_type` because every rescue query also requires Dog, and the collection has 5,589 dogs out of 10,000 animals. `ensure_rescue_index()` creates the index only if that key pattern is missing, so running it again changes nothing.

To keep measuring the old plan after the index existed, I used the `$natural` hint to force a collection scan instead of dropping the index. `compare_rescue_query()` runs each rescue query both ways, reads the `explain()` output, and averages the time of 30 full runs. With the index, `explain()` shows a FETCH stage on top of an IXSCAN, which means MongoDB scans the index first and then fetches only the matching documents (MongoDB, n.d.-a).

**Table 1. Rescue query plans with and without the compound index (10,000 records)**

| Rescue type | Returned | No index (COLLSCAN): keys, docs examined | No index: avg time | Compound index (FETCH > IXSCAN): keys, docs examined | Index: avg time |
|---|---|---|---|---|---|
| Water | 17 | 0 keys, 10,000 docs | 10.603 ms | 21 keys, 17 docs | 0.626 ms |
| Mountain or Wilderness | 5 | 0 keys, 10,000 docs | 9.457 ms | 12 keys, 5 docs | 0.548 ms |
| Disaster or Individual Tracking | 4 | 0 keys, 10,000 docs | 9.519 ms | 10 keys, 4 docs | 0.534 ms |

<p class="caption">Times are the average of 30 runs of the full query on my laptop.</p>

![Bar chart on a log scale: without the index MongoDB examined 10,000 documents for each rescue query; with the compound index it examined 17 for Water, 5 for Mountain or Wilderness, and 4 for Disaster or Individual Tracking](/assets/images/rescue_query_docs_examined.png)

<p class="caption">Figure 1. Documents examined per rescue query, before and after the compound index.</p>

Keys examined is a little higher than the number returned, such as 21 keys for 17 Water results, because the query uses `$in` on several breeds plus an age range, so the scan works through several ranges of keys. The trade-off is that MongoDB has to keep the index current on every insert, update, and delete (MongoDB, n.d.-b). I accepted that cost because the rescue filters are what the dashboard is built around.

For access, I created two users in the admin database. `aac_read` has the built-in read role on `aac`, and the dashboard uses it. `aac_admin` has readWrite on `aac` and is the only login meant for creating, updating, or deleting records. MongoDB grants access through roles like these (MongoDB, n.d.-d). The logins come from the environment variables `AAC_READ_USER`, `AAC_READ_PASS`, `AAC_ADMIN_USER`, and `AAC_ADMIN_PASS`, so no password is in the source. The class quotes the password in the connection URI so symbols cannot break it, never logs it, and refuses create, update, and delete on the read connection. Update and delete now require a non-empty string `animal_id`, and update only accepts a non-empty `$set`. I tested this against the live database with a throwaway document that I deleted afterward, and the collection count stayed at 10,000.

There is one limit I need to be clear about. After creating the users, I tested a write as the read-only user directly against MongoDB, outside my class, and it still worked. Access control is not enabled on my local server, and MongoDB does not enable it by default (MongoDB, n.d.-d). Until authorization is turned on, the users and roles exist, but the server does not enforce them. What enforced them at that point was my `AnimalShelter` class. For the final ePortfolio I turned MongoDB authorization on, and the server now enforces the roles itself (see Final Polish below).

### What I Learned

The main design decision was one compound index instead of three single-field indexes, and it only works if the order is right. Seeing documents examined drop from 10,000 to 17, 5, and 4 made the point better than the times did. It is like finding a tote by line, then zone, then the age of the load, instead of walking the whole warehouse. The security test taught me more than the index did. Creating the users was not the same as the server enforcing them. The application checks and the database roles are two different layers. In controls terms, a software interlock is not the same as the lockout on the panel, and both matter. I also learned to test the case I expected to fail, not only the case I expected to work.

### Feedback I Incorporated

Professor Sanford's Milestone One feedback asked me to state the weakness and the fix clearly, so I state both at the start. His Milestone Four feedback said enabling MongoDB authorization remains essential, because application-level restrictions alone cannot prevent unauthorized database access. I agree, and the Final Polish section below shows where that stands.

### Course Outcomes

- **Outcome 4, fully met:** a compound index designed from the real queries, ordered by the ESR guideline, and proved with `explain()` before and after, while keeping the old plan measurable with the `$natural` hint.
- **Outcome 5, fully met:** credentials stay out of the source, there are separate read and admin roles, the application refuses writes on the read login, and update and delete cannot take a broad query. For the final ePortfolio I added the server-side lock, MongoDB authorization, and verified that the server rejects unauthenticated access and writes from the read-only login.
- **Outcome 2, supported:** comments, the explain() comparison cell, Table 1, and this narrative.
- **Outcome 3** is shown in [Algorithms and Data Structures](/algorithms/).

## Final Polish

<div class="polish" markdown="1">
**Automated tests (done).** The 25 tests in `test_crud.py` include the Enhancement Three guards: update and delete refuse an empty query, a breed-only query, an operator in place of an ID, and an update without `$set`, and the read-only login cannot create, update, or delete. All 25 passed on December 13, 2026.

**MongoDB authorization (done and verified).** On December 13, 2026, I enabled MongoDB authorization on my local server. First, I added an administrator login with the root role, `aac_root`, so users can still be managed with access control on, and I gave `aac_admin` and `aac_read` access to the `aac_test` test database so the automated tests can run. Then I added `authorization: enabled` to `mongod.cfg`, kept a backup of the original file, and restarted the MongoDB service. After the restart I checked each login directly against MongoDB:

| Check | Result |
|---|---|
| MongoDB service after the restart | Running |
| Unauthenticated `find_one` on `aac.animals` | Rejected by the server (code 13, Unauthorized) |
| `aac_read` counts `aac.animals` | Allowed, 10,000 documents |
| `aac_read` tries `insert_one` | Rejected by the server (code 13, Unauthorized) |
| `aac_admin` inserts a test document, then deletes it | Allowed; test document removed |
| `aacuser` counts `aac.animals` | Allowed, 10,000 documents |
| Final count of `aac.animals` | 10,000, with no test documents left over |

I then reran the 25 automated tests against the server with authorization on, and all 25 passed. The panel lockout is now in place next to the software interlock: even someone who connects to MongoDB outside my dashboard has to log in, and the read-only login cannot change the data.
</div>

## The Dashboard

![Dashboard with the Mountain or Wilderness Rescue filter selected, showing the matching dogs in the table, the breed pie chart, and a map marker](/assets/images/dashboard_mountain_rescue.png)

<p class="caption">Figure 2. Mountain or Wilderness Rescue filter, one of the queries the compound index serves.</p>

![Dashboard with the Disaster or Individual Tracking filter selected, showing the matching dogs in the table, the breed pie chart, and a map marker](/assets/images/dashboard_disaster_rescue.png)

<p class="caption">Figure 3. Disaster or Individual Tracking filter.</p>

## References

MongoDB. (n.d.-a). *Explain results*. MongoDB Manual. https://www.mongodb.com/docs/manual/reference/explain-results/

MongoDB. (n.d.-b). *Indexes*. MongoDB Manual. https://www.mongodb.com/docs/manual/indexes/

MongoDB. (n.d.-c). *Compound indexes*. MongoDB Manual. https://www.mongodb.com/docs/manual/core/index-compound/

MongoDB. (n.d.-d). *Role-based access control in self-managed deployments*. MongoDB Manual. https://www.mongodb.com/docs/manual/core/authorization/
