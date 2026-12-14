---
layout: page
title: Code Review
permalink: /code-review/
---

# Code Review: Grazioso Salvare Dashboard

**Christian Drew**  
CS 499: Computer Science Capstone  
Southern New Hampshire University

## Code Review Video

<!-- VIDEO LINK: replace the next line with  **[Watch my code review on YouTube](https://youtu.be/VIDEO_ID)**  once the video is uploaded -->
**Code review video:** link to be added.

In the video, I walk through the running dashboard and its source code. I explain what the existing code does, analyze its weaknesses in software design, algorithms, and databases, describe my planned enhancement for each category, and connect each one to the course outcomes. This page is the written version of the same review, updated to show where each enhancement ended up.

## Overview

This is the code review of my CS 340 Client/Server Development artifact, the Grazioso Salvare animal shelter dashboard. Grazioso Salvare trains dogs for search and rescue. The dashboard is a Python Dash (JupyterDash) notebook, `ProjectTwoDashboard.ipynb`, and a CRUD module, `CRUD_Python_Module.py`. The module's `AnimalShelter` class connects to a MongoDB collection of 10,000 Austin Animal Center records. Users filter dogs by rescue type and see the results in a data table, a breed pie chart, and a map.

**Original code reviewed:** [CRUD_Python_Module.py](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/CRUD_Python_Module.py) · [ProjectTwoDashboard.ipynb](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) (view on GitHub) · [Download zip](/downloads/CS499_Original_CS340_Code_Christian_Drew.zip). The original had a hardcoded database password, which I removed from the published copy.

I used one artifact for all three categories because it has a clear software design side, a search algorithm side, and a database side. This page is the polished written version of the code review. For each category it states what the code did at the time of the review, what was weak, and the specific enhancement. Where an enhancement is already done, the status is noted. That addresses the Milestone One feedback that the design and algorithms analysis was thinner and the planned enhancements were not clearly established.

## Software Design and Engineering

**What the code did.** `AnimalShelter` is the only class that talks to MongoDB. It holds the connection and the create, read, update, and delete methods. The dashboard creates that class and calls `read` to load the table, so every feature on the screen depends on this module. Keeping the database code in one place is a good design choice.

**Weaknesses.**
- The database username and password were written directly in the code in two places: the CRUD module and the dashboard notebook. Anyone with the source could see the login.
- Errors were only printed. A print message shows once and then is gone. There was no date, time, or saved record of what went wrong.
- Structure and comments were uneven. Host, port, database, and collection were written in capital letters as if they were constants. There was a leftover "Update for mod 5 project" comment, and the methods did not have consistent docstrings.
- There were no automated tests. The only way to know the CRUD methods worked was to run the dashboard and look.

**Enhancement.** Remove the username and password from both files and read them from environment variables, with a clear error if a variable is missing. Replace the print statements with Python's `logging` module so each error is saved to a log file with the date, time, level, and message. Clean up the connection code and comments, and add a header and docstrings so another developer can follow the code.

**Status.** Completed and submitted as Enhancement One (Milestone Two). The password is no longer in the source. Errors and important events are written to `crud.log` and `dashboard.log`. The full write-up and the enhanced source are on the [Software Design and Engineering](/software-design/) page. For the final ePortfolio I also added the automated tests listed as a weakness above: 25 unittest tests, all passing ([Final Code and Tests](/final-code/)).

**Skills and outcomes.** This shows secure coding, error handling, and code that another developer can maintain. It supports outcome 5, a security mindset, by removing an exposed password. It supports outcome 4, using industry tools and techniques, because logging is how problems are tracked in real systems.

## Algorithms and Data Structures

**What the code did.** At startup the dashboard called `read` with an empty query and loaded every animal into a pandas DataFrame. A `rescue_queries` dictionary held one query for each rescue type (Water, Mountain, Disaster), and looking up a query by name is a constant-time step. Clicking a rescue type ran that query again. Typing in a column filter box under Animal ID checked the rows already on screen, one at a time.

**Weaknesses.**
- Finding one animal by ID was a linear search. The table's built-in filter checks each row until it finds a match, so it is O(n). With 10,000 records, one lookup can take 10,000 checks.
- The records were not kept in a sorted structure that would allow a faster lookup.
- There was no dedicated search by animal ID, which is the most direct way staff would look up one dog.

**Enhancement.** Add a search by animal ID that uses binary search. Sort the records by `animal_id` once, then on each search check the middle record, keep the half that can still contain the ID, and repeat. Binary search is O(log n). For 10,000 records that is at most 14 checks, because 2 to the 14th power is 16,384. The trade-off is that binary search only works on sorted data, and sorting is O(n log n), which costs more than one linear search. Sorting on every search would be slower than the linear search it replaces, so the sort is done once and the sorted list is kept. Compare three methods with real timings and with MongoDB's `explain()` output: the linear search, the Python binary search, and a MongoDB query with and without an index on `animal_id`. Include the pseudocode and a flowchart.

**Status.** Completed for Milestone Three (Enhancement Two). On the laptop, the one-time sort of 10,000 records took 4.55 ms. Binary search stayed between 11 and 14 checks (about 2.3 to 2.8 microseconds) wherever the ID was. Linear search grew with position, up to about 1.5 ms for the last record. The 10,000 records hold 9,860 different IDs, because some animals have more than one outcome record, so the search also collects matching neighbors. For the final ePortfolio, the sorted cache now rebuilds itself automatically after a create, update, or delete, so the dashboard no longer has to be restarted. Full write-up: [Algorithms and Data Structures](/algorithms/).

**Skills and outcomes.** This shows choosing an algorithm based on its trade-offs and measuring performance instead of relying on theory alone. It supports outcome 3, designing and evaluating computing solutions using algorithmic principles while managing design trade-offs.

## Databases

**What the code did.** The data lives in the MongoDB database `aac`, collection `animals`. Each animal is a document with fields such as animal ID, breed, sex, age in weeks, outcome type, and location. The program connected with one user, `aacuser`. Rescue queries used operators such as `$in` for a list of breeds and `$gte` / `$lte` for an age range.

**Weaknesses.**
- The fields the rescue queries search on, such as breed, sex, and age in weeks, did not have indexes. Without an index, MongoDB has to look at every document for every query. `explain()` showed a collection scan (COLLSCAN).
- There was only one login, and it had full read and write access. Staff who only need to view data were using an account that could also update or delete records. That breaks least privilege.
- Update and delete checked that the input was a dictionary, but they did not check what was inside it. A badly built query could still change or remove many records at once.

**Enhancement.** Add indexes on the fields the rescue filters search, and run `explain()` before and after to show the change from a collection scan to an index scan. Create separate MongoDB users: a read-only user for the dashboard, and an admin user only for adding, changing, or removing records. Store those logins in environment variables, which ties back to the software design enhancement. Tighten the input checks on update and delete.

**Status.** Completed for Milestone Four (Enhancement Three). The compound index on animal_type, sex_upon_outcome, breed, and age_upon_outcome_in_weeks changed every rescue query from a collection scan of 10,000 documents to an index scan that examined only the matching documents (17, 5, and 4). The dashboard now uses a read-only login, a separate admin login handles changes, and update and delete require a specific animal_id. For the final ePortfolio I enabled MongoDB authorization on the server, so the server itself enforces the roles. Afterward, an unauthenticated read and an insert by the read-only login were both rejected. Full write-up: [Databases](/databases/).

**Skills and outcomes.** This shows database performance tuning, role-based access control, and protecting data. Indexes support outcome 4. Separate roles and input checks support outcome 5.

## Course Outcomes

- **Outcome 1** (collaboration) is shown through this code review. Code review is how teams share feedback and improve code together.
- **Outcome 2** (communication) is shown through the video, the code comments, and the written narratives.
- **Outcome 3** (algorithms and design trade-offs) is shown by the binary search enhancement and the comparison with MongoDB.
- **Outcome 4** (industry tools and techniques) is shown by logging, MongoDB `explain()`, indexes, and automated tests.
- **Outcome 5** (security mindset) is shown by moving the password out of the source, the separate read-only and admin logins, the guards on update and delete, and MongoDB authorization, which is now enabled and verified on the server.
