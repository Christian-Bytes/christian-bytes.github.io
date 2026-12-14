Grazioso Salvare dashboard - Enhancement Three (Databases)

Author: Christian Drew
Course: CS 499 Computer Science Capstone, Southern New Hampshire University
Artifact: Grazioso Salvare animal shelter dashboard (CS 340 Client/Server Development)

Submitted as Milestone Four (November 29, 2026). Starts from Enhancement Two.

Changes: one compound index on animal_type, sex_upon_outcome, breed,
age_upon_outcome_in_weeks (ESR order) with explain() before and after; two
logins, aac_read (dashboard) and aac_admin (create/update/delete), read from
AAC_READ_USER / AAC_READ_PASS and AAC_ADMIN_USER / AAC_ADMIN_PASS; writes
refused on the read login; update and delete require an animal_id, and update
only accepts a non-empty $set.

No password is stored in these files. Same Python packages as Enhancement Two.
