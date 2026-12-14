---
layout: page
title: Algorithms and Data Structures
permalink: /algorithms/
---

**Christian Drew** · CS 499 Computer Science Capstone · Southern New Hampshire University

<div class="glance" markdown="1">
**Artifact:** Grazioso Salvare animal shelter dashboard (Python, Dash, MongoDB)  
**First created:** CS 340 Client/Server Development, in an earlier term  
**Enhanced:** CS 499, Enhancement Two, submitted as Milestone Three (November 29, 2026), polished for the final ePortfolio (December 13, 2026)  
**Course outcomes shown:** 3 (algorithmic principles and design trade-offs), fully met; also supports 2 (communication) and 4 (tools such as MongoDB explain() and indexes)
</div>

## Summary

The only way to find one animal by ID was the data table's column filter, a linear search, O(n), up to 10,000 checks. I sorted the records once, O(n log n), and wrote my own binary search, O(log n), which needs at most 14 checks. I measured it against linear search and against MongoDB with and without an index, counting checks and documents examined instead of trusting the stopwatch alone. For the final ePortfolio, the sorted cache now rebuilds itself automatically after the data changes.

## View the Code

Each enhancement built on the one before it, so the "before" for this page is the Enhancement One code. That makes the diff show only the algorithm and data structure changes. The true CS 340 original is also linked. (Its hardcoded password was removed before publishing.)

| Version | CRUD module | Dashboard notebook |
|---|---|---|
| Original (CS 340) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/CRUD_Python_Module.py) · [Download](/artifacts/1-original-cs340/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) · [Download](/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) |
| Starting point: Enhancement One | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/2-enhancement-one/CRUD_Python_Module.py) · [Download](/artifacts/2-enhancement-one/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/2-enhancement-one/ProjectTwoDashboard.ipynb) · [Download](/artifacts/2-enhancement-one/ProjectTwoDashboard.ipynb) |
| Enhancement Two | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/3-enhancement-two/CRUD_Python_Module.py) · [Download](/artifacts/3-enhancement-two/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/3-enhancement-two/ProjectTwoDashboard.ipynb) · [Download](/artifacts/3-enhancement-two/ProjectTwoDashboard.ipynb) |

- Zip: [Enhancement Two code](/downloads/CS499_Enhancement_Two_Algorithms_Christian_Drew.zip)
- Narrative as a Word document: [CS499_Milestone3_Narrative_Christian_Drew.docx](/narratives/CS499_Milestone3_Narrative_Christian_Drew.docx)

### Key Code: My Binary Search

```python
def binary_search(animals_sorted, target_id):
    """O(log n). Every check removes half of what is left,
    so 10,000 records need at most 14 checks (2^14 = 16,384)."""
    low, high, checks = 0, len(animals_sorted) - 1, 0
    while low <= high:
        middle = (low + high) // 2          # go to the middle of what is left
        middle_id = animals_sorted[middle]["animal_id"]
        checks += 1
        if middle_id == target_id:          # found it
            return {"record": animals_sorted[middle], "index": middle, "checks": checks}
        elif target_id < middle_id:         # ID is in the left half
            high = middle - 1
        else:                               # ID is in the right half
            low = middle + 1
    return {"record": None, "index": -1, "checks": checks}
```

## Narrative

### The Artifact

The artifact is the same Grazioso Salvare animal shelter dashboard I used for Enhancement One. I first built it in Codio during CS 340 Client/Server Development and have been improving it locally during CS 499. `ProjectTwoDashboard.ipynb` is a Dash (JupyterDash) dashboard, and `CRUD_Python_Module.py` holds the `AnimalShelter` class that reads a MongoDB collection of 10,000 Austin Animal Center records. Users filter dogs by rescue type and see the results in a data table, a breed pie chart, and a map. I started this enhancement from the Enhancement One code.

### Why I Included It

I selected this artifact for the algorithms and data structures category because it already had a real search problem. The weakness I found in my code review was that the only way to find one animal by its ID was the filter box under the Animal ID column. That filter is a linear search. It checks the rows one at a time, so it is O(n), and with 10,000 animals one lookup can take 10,000 checks. My plan was to sort the records by `animal_id` once, search them with a binary search, which is O(log n), and compare my binary search with MongoDB's own search, with and without an index.

### How the Enhancement Improved It

In `CRUD_Python_Module.py`, I added `sort_by_animal_id()`, `linear_search()`, `binary_search()`, `find_all_matches()`, and `compare_searches()`. `binary_search()` follows my pseudocode. It checks the middle record, decides which half the ID has to be in, and drops the other half. It is how I would find a tote on a long conveyor line if the totes were in order by number: go to the middle, read the label, and then I know which half to walk. Each check cuts the line in half, so 10,000 records need at most 14 checks. I wrote the loop myself instead of using Python's bisect module so the algorithm and the number of checks are visible. `linear_search()` stays as the baseline because it works like the old column filter. In the dashboard, I added an Animal ID search box with Search and Clear buttons and a comparison panel that shows all four search methods for the last ID searched.

![Flowchart of my binary search: set low and high, loop while low is at most high, compare the middle ID to the target, return the record if equal, otherwise move high or low and repeat, and return not found when low passes high](/assets/images/binary_search_flowchart.png)

<p class="caption">Figure 1. Flowchart of my binary search.</p>

The main design trade-off is the sort. Binary search only works on sorted data, and sorting is O(n log n), which costs more than one linear search. My first pseudocode sorted inside the function, but that would mean sorting on every search, which would be slower than the linear search I was replacing. So I moved the sort out of the function and used Python's built-in `sorted()` with `animal_id` as the key (Python Software Foundation, n.d.). The dashboard sorts the full list once when it loads, sorts each rescue view the first time it is used, and keeps those sorted lists. On my laptop, the one-time sort of 10,000 records took 4.55 ms. A linear search for the middle record took 667.3 microseconds and a binary search took 2.5, so the sort paid for itself after about seven searches. I also checked the data before relying on IDs. The 10,000 records hold 9,860 different animal IDs, because 138 animals have more than one outcome record. Binary search lands on one of them, so `find_all_matches()` checks the records on each side of the match. Because the list is sorted, any copies are right next to it, so the cost stays at O(log n + k), where k is the number of matches.

To compare with MongoDB, I timed the same four IDs four ways: the first, middle, and last records in the order MongoDB returns them, plus A500000, which is not in the data. I also counted checks and read MongoDB's `explain()` output, because those numbers do not change from run to run the way time does. Without an index, MongoDB has to scan every document (MongoDB, n.d.-b). I then created a non-unique index on `animal_id`. After that, `explain()` showed EXPRESS_IXSCAN, the fast index scan MongoDB 8 uses for simple exact matches (MongoDB, n.d.-a).

**Table 1. Search comparison for the same four animal IDs (10,000 records)**

| Method | Big O | A746874 (first) | A715120 (middle) | A728994 (last) | A500000 (not in data) |
|---|---|---|---|---|---|
| Python linear search (before) | O(n) | 1 check, 0.4 µs | 5,001 checks, 667.3 µs | 10,000 checks, 1,542.3 µs | 10,000 checks, 1,416.0 µs |
| My binary search (enhancement) | O(log n) | 13 checks, 2.8 µs | 12 checks, 2.5 µs | 11 checks, 2.3 µs | 14 checks, 2.5 µs |
| MongoDB, no index (COLLSCAN) | O(n) | 1 doc, 355.5 µs | 5,001 docs, 3,305.2 µs | 10,000 docs, 7,271.4 µs | 10,000 docs, 7,187.7 µs |
| MongoDB, animal_id index (EXPRESS_IXSCAN) | O(log n) | 1 key, 1 doc, 357.5 µs | 1 key, 1 doc, 321.5 µs | 1 key, 1 doc, 466.3 µs | 0 keys, 0 docs, 386.0 µs |

<p class="caption">Times are averages per lookup on my laptop. Python lookups were repeated 1,000 times and MongoDB lookups 200 times. MongoDB times include the round trip to the local database server.</p>

![Bar chart on a log scale comparing records checked: linear search needs 1, 5,001, 10,000, and 10,000 checks for the four IDs, while binary search needs 13, 12, 11, and 14](/assets/images/search_checks_linear_vs_binary.png)

<p class="caption">Figure 2. Records checked by linear search and by my binary search for the same four IDs.</p>

The results matched the Big O. My binary search stayed between 11 and 14 checks wherever the ID was, including the missing ID. Linear search grew with position, and its worst case was more than 500 times slower. It did win for the very first record, which is the best case of O(n). MongoDB with the index stayed between about 0.32 and 0.47 milliseconds for every ID. My in-memory binary search was faster than the indexed query, but that is not a fair win: the MongoDB time includes the trip to the server, and my search only works because the records were already loaded and sorted. My conclusion is that when the data lives in the database and can change, the index is the better tool, because MongoDB keeps it current as documents change (MongoDB, n.d.-b). When the data is already loaded in memory, like the records behind the dashboard table, a binary search on a kept sorted list is the better fit.

### What I Learned

The biggest thing I learned is that the sort is where the real decision is. The binary search loop is short, but my own pseudocode had the sort inside the function, and when I traced it, sorting on every search would have been slower than the linear search it replaced. Moving the sort out is what makes O(log n) worth it. It is like setting up a line before a shift: the setup takes time once, and every tote after that moves faster. I also learned not to trust only the stopwatch. Repeating and averaging made the times usable, and counting checks and documents examined gave numbers that came out the same every time. I assumed every animal ID was unique, but 138 IDs show up more than once, which is why I added `find_all_matches()`. In controls, I would not blame a sensor for the network delay between it and the HMI, and the same idea kept me from calling MongoDB slow when most of its time was the round trip.

### Feedback I Incorporated

Professor Sanford's Milestone One feedback asked me to go deeper on algorithm analysis and to state the weakness and fix clearly, so I state them up front and back the analysis with Table 1. His Module One and Module Four feedback asked me to evaluate binary search against MongoDB's own search and to count the sorting cost and index overhead, so the comparison includes the one-time sort, the database round trip, and the cost of keeping an index current. After Milestone Three, he suggested automatic cache invalidation so the search stays accurate without restarting the dashboard. I added it for the final ePortfolio (see Final Polish below).

### Course Outcomes

- **Outcome 3, fully met:** I replaced an O(n) search with an O(log n) search, wrote the Big O into the comments, evaluated the design with measurements, and managed the trade-offs: sort once, handle duplicate IDs, decide when MongoDB's index beats my own search, and decide when a cache must be rebuilt.
- **Outcome 2, supported:** comments that explain each choice, the comparison panel, the flowchart, and this narrative.
- **Outcome 4, supported:** MongoDB `explain()` and indexes.
- **Outcome 5** is not the focus of this enhancement. It is shown in [Software Design and Engineering](/software-design/) and [Databases](/databases/).

## Final Polish

<div class="polish" markdown="1">
**Automatic cache invalidation (done).** Before, the sorted list went stale after a create, update, or delete, and the dashboard had to be restarted. Now every successful write bumps a shared data version number and clears the cached list, so the next search re-sorts fresh data. A rejected write keeps the cache, because nothing changed. A cached list also expires after 300 seconds so changes made by another program are picked up. The trade-off is that the first search after a write pays the O(n) read and O(n log n) sort again, while searches with no writes in between stay O(log n). MongoDB change streams could push outside changes instead of using an age limit, but they need a replica set, and my local server is a single instance. Seven automated tests prove the cache rebuilds after create, update, and delete, survives a rejected write, updates across two connections, and expires by age. See [Final Code and Tests](/final-code/).
</div>

## References

MongoDB. (n.d.-a). *Explain results*. MongoDB Manual. https://www.mongodb.com/docs/manual/reference/explain-results/

MongoDB. (n.d.-b). *Indexes*. MongoDB Manual. https://www.mongodb.com/docs/manual/indexes/

Python Software Foundation. (n.d.). *Sorting techniques*. https://docs.python.org/3/howto/sorting.html
