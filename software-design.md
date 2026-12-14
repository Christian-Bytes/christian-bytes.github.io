---
layout: page
title: Software Design and Engineering
permalink: /software-design/
---

**Christian Drew** · CS 499 Computer Science Capstone · Southern New Hampshire University

<div class="glance" markdown="1">
**Artifact:** Grazioso Salvare animal shelter dashboard (Python, Dash, MongoDB)  
**First created:** CS 340 Client/Server Development, in an earlier term, in Codio  
**Enhanced:** CS 499, Enhancement One, submitted as Milestone Two (November 15, 2026), polished for the final ePortfolio (December 13, 2026)  
**Course outcomes shown:** 4 (well-founded tools and techniques) and 5 (security mindset), fully met for this enhancement; also supports 2 (communication)
</div>

## Summary

The original code had the database password written in two files, printed its errors to the screen and lost them, and placed the map marker using column numbers. I moved the login into an environment variable with a fail-safe check, replaced print statements with timestamped logging, tightened the input checks, and switched the map to named columns. For the final ePortfolio I also added the automated tests my instructor asked for.

## View the Code

The original is the true CS 340 starting code. **The original had a hardcoded database password. I removed it from this published copy and left a comment where it was.** Nothing else in the original was changed.

| Version | CRUD module | Dashboard notebook |
|---|---|---|
| Original (CS 340) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/CRUD_Python_Module.py) · [Download](/artifacts/1-original-cs340/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) · [Download](/artifacts/1-original-cs340/ProjectTwoDashboard.ipynb) |
| Enhancement One | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/2-enhancement-one/CRUD_Python_Module.py) · [Download](/artifacts/2-enhancement-one/CRUD_Python_Module.py) | [View on GitHub](https://github.com/Christian-Bytes/christian-bytes.github.io/blob/main/artifacts/2-enhancement-one/ProjectTwoDashboard.ipynb) · [Download](/artifacts/2-enhancement-one/ProjectTwoDashboard.ipynb) |

- Run instructions: [README.txt](/artifacts/2-enhancement-one/README.txt)
- Zip: [Original CS 340 code](/downloads/CS499_Original_CS340_Code_Christian_Drew.zip) · [Enhancement One code](/downloads/CS499_Enhancement_One_Software_Design_Christian_Drew.zip)
- Narrative as a Word document: [CS499_Milestone2_Narrative_Christian_Drew.docx](/narratives/CS499_Milestone2_Narrative_Christian_Drew.docx)

### Before and After

**Before (CS 340), password in the source:**

```python
def __init__(self, username='aacuser', password='REDACTED'):  # value removed for publishing
    ...
    self.client = MongoClient('mongodb://%s:%s@%s:%d/?authSource=admin'
                              % (username, password, HOST, PORT))
```

**After (Enhancement One), read from the environment with a fail-safe:**

```python
if password is None:
    password = os.environ.get("AAC_PASS")
if not password:
    logger.error("AAC_PASS environment variable is not set")
    raise ValueError("AAC_PASS environment variable is not set")
```

**Before, map marker by column position:** `dff.iloc[row,13], dff.iloc[row,14]`  
**After, by column name:** `dff.loc[row, 'location_lat'], dff.loc[row, 'location_long']`

## Narrative

### The Artifact

The artifact I enhanced is the Grazioso Salvare animal shelter dashboard that I first developed in Codio during my CS 340 Client/Server Development course. It was built for a fictional rescue organization to find dogs in the Austin Animal Center database that meet rescue criteria. It is a Python client-server application that uses a Dash (JupyterDash) front end and a MongoDB database of 10,000 animal records. `CRUD_Python_Module.py` defines an `AnimalShelter` class with create, read, update, and delete methods that talk to the animals collection. `ProjectTwoDashboard.ipynb` is the interactive dashboard, with radio buttons to filter animals by rescue type (Water, Mountain, Disaster, or Reset), a data table of matching records, a breed pie chart, and a Leaflet map that plots the selected animal's location.

### Why I Included It

I selected this artifact because it is the strongest example of my software design and engineering work in the Computer Science program. It shows that I can build an application with a database backend, a reusable Python class, and an interactive user interface. The `AnimalShelter` class demonstrates structured CRUD design, and the dashboard shows how I present data through filters, a table, a chart, and a map. Those are skills I can walk an employer through, and they connect to my work as an Automation and Controls Technician at Walmart, supporting Symbotic, Honeywell, and Dematic systems, where I need software that is maintainable, traceable, and safe to run.

### How the Enhancement Improved It

The constructor in `CRUD_Python_Module.py` had a hardcoded password, and the notebook had a second copy of the same credential. I removed both. The password is now read from the `AAC_PASS` environment variable with `os.environ.get`, and the constructor raises a `ValueError` if the variable is missing. That fail-safe is like an interlock that will not let a line start without its permissive. A search of the enhanced folder confirmed that the password no longer appears in the source. The OWASP Foundation (n.d.) warns that credentials are often left in source code in plaintext and recommends managing secrets outside the code.

I replaced the four `print()` error messages in the create, read, update, and delete methods with Python's logging module. The CRUD module now writes timestamped INFO, WARNING, and ERROR lines to `crud.log`. The log records the username but never the password. The dashboard writes a separate `dashboard.log` that records when records load and each filter selection, including the count of matching animals. The Python Software Foundation (n.d.) describes logging as a way to record events so they can be reviewed later, which is more useful than a print statement that disappears when the program stops. In my work, that difference is like an HMI alarm history compared with a light that only blinks while the fault is active.

I tightened the input checks as well. Non-dictionary data or queries and empty updates are logged as warnings. An empty delete query is blocked and logged so the whole collection cannot be wiped, and the read method rejects non-dictionary queries. On the dashboard, I changed the map marker from positional columns 13, 14, 4, and 9 to the named columns `location_lat`, `location_long`, `breed`, and `name`. I found that fragility during my code review. It is like using tag names instead of hardcoded I/O slot numbers, so adding or removing a column no longer breaks the map. I also added file headers with my name, the course, the date, the purpose, and a list of changes, along with docstrings and cleaner comments, removed leftover code, added a clear error if the logo is missing, and replaced deprecated pandas inplace drops.

After the changes, I tested the enhanced files. The database connected using the `AAC_PASS` environment variable, all 10,000 records loaded, and the Water, Mountain, and Disaster filters returned 17, 5, and 4 records. The map marker placed correctly using the column names.

### What I Learned

The most useful thing I learned was how environment variables work. I set `AAC_PASS` as a Windows user environment variable. An application has to be closed and reopened before it can see a new variable, which is easy to miss if the window was already open. While I was editing the constructor, I ran into the difference between `None` and the string `"None"`. With quotes, the code would have skipped the environment variable and tried to log in with that word as the password. I also learned that secrets can hide in more than one file. I found a second hardcoded password in the notebook after I had already removed the one in the CRUD module.

The hardest part was getting the original Codio project running locally in Visual Studio and VS Code with MongoDB. JupyterDash and Flask had some quirks as I tested the dashboard. I am more confident now in reading existing code, finding security and design problems, and making focused changes without breaking what already works. That is the same habit I use at work: change one thing at a time, keep a record of what happened, and do not leave a credential or a hardwired address where the next person can trip over it.

### Feedback I Incorporated

In the Milestone One code review, Professor Sanford said my software design analysis was less developed and my planned enhancements were not clearly established. On this page and on the [code review](/code-review/) page, I state each weakness and its fix directly: the password was in the source, and I moved it to an environment variable; errors were only printed, and I added logging; the map used column numbers, and I switched to column names. After Milestone Two, he suggested automated tests for database operations and invalid inputs. I added them for the final ePortfolio (see Final Polish below).

### Course Outcomes

- **Outcome 4, fully met for this enhancement:** logging, environment-variable configuration, named-column lookups, file headers and docstrings, and the automated test suite.
- **Outcome 5, fully met for this enhancement:** the password is out of the source, the code fails safe if `AAC_PASS` is missing, an empty delete is blocked, and the password is never logged.
- **Outcome 2, supported:** file headers, comments, and this narrative.
- **Outcomes 1 and 3** are not the focus of this enhancement. Outcome 1 is shown in my code review, and outcome 3 in [Algorithms and Data Structures](/algorithms/).

## Final Polish

<div class="polish" markdown="1">
**Automated tests (done).** Professor Sanford's Milestone Two feedback asked for automated tests for database operations and invalid inputs. `test_crud.py` now has 25 unittest tests. They check create, read, update, and delete, plus the inputs each method must refuse: non-dictionary data, an empty or breed-only query on update or delete, an update without `$set`, and a write attempted on the read-only login. The database tests run against a separate `aac_test` database and clean up after themselves, and the last test confirms the real `aac.animals` collection still has the same number of records. All 25 tests passed on my laptop with Python 3.12 on December 13, 2026. See [Final Code and Tests](/final-code/) and the [test results](/artifacts/5-final/test_results.txt).
</div>

## The Dashboard

![Grazioso Salvare dashboard at start-up, showing the logo, rescue-type radio buttons, the data table of all animals, a breed pie chart, and a map of Austin](/assets/images/dashboard_starting_state.png)

<p class="caption">Figure 1. Starting state of the dashboard with the full data set. The Enhancement One changes are in the source code, so the screen looks the same.</p>

![Dashboard with the Water Rescue filter selected, showing the matching dogs in the table, their breeds in the pie chart, and the selected dog on the map](/assets/images/dashboard_water_rescue.png)

<p class="caption">Figure 2. Water Rescue filter applied.</p>

## References

OWASP Foundation. (n.d.). *Secrets management cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html

Python Software Foundation. (n.d.). *Logging HOWTO*. https://docs.python.org/3/howto/logging.html
