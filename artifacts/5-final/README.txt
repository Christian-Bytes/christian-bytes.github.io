Grazioso Salvare dashboard - Final code and automated tests

Author: Christian Drew
Course: CS 499 Computer Science Capstone, Southern New Hampshire University
Artifact: Grazioso Salvare animal shelter dashboard (CS 340 Client/Server Development)

Date: December 13, 2026 (Module Seven final polish)

This is the finished version: all three enhancements plus the final polish
from Prof. Sanford's feedback.

Files
- CRUD_Python_Module.py      AnimalShelter class with CRUD, read/admin roles,
                             binary search, indexes, and automatic cache
                             invalidation after create, update, and delete
- ProjectTwoDashboard.ipynb  Dash dashboard. Cached search views rebuild
                             automatically when the data changes.
- test_crud.py               25 automated tests (Python unittest)
- test_results.txt           Output of the test run on December 13, 2026
- Grazioso Salvare Logo.png  Logo used by the notebook

Setup
1. MongoDB on localhost:27017 with the AAC data in the aac database, animals
   collection.
2. Users aac_read (read on aac) and aac_admin (readWrite on aac), created in
   the admin database. For the tests, aac_admin also needs readWrite on
   aac_test and aac_read needs read on aac_test.
3. Environment variables: AAC_READ_USER, AAC_READ_PASS, AAC_ADMIN_USER,
   AAC_ADMIN_PASS. Do not put passwords in any project file. On Windows,
   close and reopen an app after setting a variable so it can see it.

Run the tests (from this folder):
    python -m unittest -v test_crud
The database tests use aac_test.animals_test only, clean up after every test,
and confirm at the end that the real aac.animals count did not change.

Run the dashboard: open ProjectTwoDashboard.ipynb and Run All.

Do not commit crud.log, dashboard.log, or __pycache__.
