Grazioso Salvare dashboard - Enhancement Two (Algorithms and Data Structures)

Author: Christian Drew
Course: CS 499 Computer Science Capstone, Southern New Hampshire University
Artifact: Grazioso Salvare animal shelter dashboard (CS 340 Client/Server Development)

Submitted as Milestone Three (November 29, 2026). Starts from Enhancement One.

Changes: sort once by animal_id, O(n log n); my own binary search, O(log n);
linear search kept as the O(n) baseline; find_all_matches() for duplicate IDs;
compare_searches() times linear vs. binary vs. MongoDB with and without an
animal_id index and reads explain(). The dashboard adds an Animal ID search
box and a comparison panel.

Needs: Python 3 with jupyter, jupyter-dash, dash, dash-leaflet, plotly, pandas,
matplotlib, numpy, pymongo; MongoDB on localhost:27017 with aac.animals loaded;
the AAC_PASS environment variable for the aacuser login. No password is stored
in these files.
