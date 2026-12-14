Grazioso Salvare dashboard — Enhancement One (software design)

Author: Christian Drew
Course: CS 499 Computer Science Capstone, Southern New Hampshire University
Date: November 29, 2026

These are the enhanced files from Milestone Two. They are the software design
and engineering version of the CS 340 dashboard. The password is not stored
in these files. It is read from the AAC_PASS environment variable.

Files
-----
- CRUD_Python_Module.py
    AnimalShelter class with create, read, update, and delete methods.
    Connects to MongoDB and writes timestamped messages to crud.log.

- ProjectTwoDashboard.ipynb
    Dash (JupyterDash) dashboard with rescue-type filters, a data table,
    a breed pie chart, and a map. Writes activity to dashboard.log.

- Grazioso Salvare Logo.png
    Required by the notebook. If this file is missing, the notebook raises
    a clear error instead of failing later.

What you need
-------------
- Python 3 with jupyter, jupyter-dash, dash, dash-leaflet, plotly, pandas,
  matplotlib, numpy, and pymongo
- MongoDB running on localhost port 27017, with the AAC data already loaded
  in the aac database, animals collection
- A database user named aacuser (created in the admin database)
- The AAC_PASS environment variable set in the account that will run the
  notebook. Do not put the password in any project file.

How to run
----------
1. Set AAC_PASS as a user environment variable. On Windows, an application
   has to be closed and reopened before it can see a new variable.
2. Keep these three files in the same folder.
3. Open ProjectTwoDashboard.ipynb in Jupyter or VS Code and run it.
   If port 8050 is already in use, run the server on a different port.

Do not commit crud.log, dashboard.log, or __pycache__ if you copy this
folder into a repository.
