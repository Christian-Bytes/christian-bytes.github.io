---
layout: home
title: Home
---

# Christian Drew

**Automation and Controls Technician | B.S. Computer Science, Southern New Hampshire University (December 2026)**

Welcome to my CS 499 Computer Science Capstone ePortfolio. I start with my professional self-assessment, then each page below walks through one part of my work on the Grazioso Salvare dashboard, with the original code, the enhanced code, and my narrative for each.

| Page | What it shows |
|---|---|
| [Code Review](/code-review/) | My code review of the original CS 340 dashboard: what it did, its weaknesses, and my plan for each category |
| [Software Design and Engineering](/software-design/) | Enhancement One: credentials out of the source, logging, input checks, named columns |
| [Algorithms and Data Structures](/algorithms/) | Enhancement Two: binary search, O(log n), measured against linear search and MongoDB |
| [Databases](/databases/) | Enhancement Three: compound index, explain() before and after, read-only and admin logins |
| [Final Code and Tests](/final-code/) | The finished version with automated tests and automatic cache invalidation |
| [Downloads](/downloads/) | Zip files of all code and the Word versions of every narrative |

# Professional Self-Assessment

*Download: [CS499_Professional_Self_Assessment_Christian_Drew.docx](/narratives/CS499_Professional_Self_Assessment_Christian_Drew.docx)*

I am an automation and controls tech at Walmart's Buckeye fulfillment center, where I support Symbotic, Honeywell, and Dematic systems. I will graduate from Southern New Hampshire University with a B.S. in Computer Science in December 2026. My goal is to work in the automation field or the datacenter field, using my degree to complement my technician work. On the floor, more of how a sorter, robot, or conveyor cell behaves lives in software and data, which is where my degree fits.

My specialization is where industrial automation and software meet: robotics, conveyors, sorters, and the control and data systems behind them. The same skills carry over to data center operations, where uptime depends on monitoring, logging, and tight control over who can change a system.

## The Program, the Portfolio, and My Goals

This ePortfolio is built around the Grazioso Salvare dashboard I first built in CS 340, Client/Server Development, which helps a rescue dog organization find dogs in 10,000 Austin Animal Center records in MongoDB. I used it for all three categories because it covers software design, search algorithms, and databases. It helped me see my strengths: reading existing code, finding the real weakness, and making focused changes without breaking what works.

Other courses added to that base. In CS 330, I built a 3D scene in OpenGL and C++ and learned to manage transforms, textures, and lighting in code. In CS 360, I built an Android inventory app backed by a SQLite database and wrote a launch plan for it. In CS 370, I trained a deep Q-learning agent to solve a maze, which showed me how a program can learn a control policy, close to what I see in robotic systems at work. In CS 465, I built the Travlr Getaways full stack web application with MongoDB, Express, Angular, and Node, including an admin login.

The course also shaped my goals, and I settled on building on my technician work. Knowing both the equipment and the software lets me troubleshoot the line and the program behind it. The ePortfolio also makes me more employable, because it is evidence, not a claim. A hiring manager can open my code, run my tests, and read why I made each decision, the same way a maintenance lead trusts a tech whose work orders are documented.

## Collaborating in a Team Environment

On my maintenance team, I regularly train and mentor new techs and peers on troubleshooting, safety, lockout/tagout, and documenting OEM vendor warranty claims. For example, I showed a peer what documentation the vendor needed, and in what format, for a failed J-arm claim that recovered $1,918.

In CS 499, code review was my practice of collaboration, because it is how teams share feedback. My code review covered the database side well, but my software design and algorithms analysis was less developed, so in each later narrative I stated the weakness and the fix up front. This supports outcome 1, building collaborative environments that enable diverse audiences to support organizational decision making. The dashboard helps rescue staff decide which dogs fit each rescue type, and the warranty claim does the same with a vendor.

I also used Git and GitHub across my courses to track changes, and in this ePortfolio I kept the original code and each enhanced version side by side so a reviewer can see exactly what changed, like a marked-up drawing set handed to the next shift.

## Communicating to Stakeholders

My oral piece was the Milestone One code review video, and my written pieces are the enhancement narratives, the code review page, this self-assessment, and my code comments. The visual pieces are the dashboard's table, chart, and map, my binary search flowchart, and my comparison tables. I decided not to post proprietary information from my work, and I write so a reader who has never seen the code can follow the weakness, the fix, and the results. Outside the artifact, my CS 360 launch plan was written for a business audience instead of an instructor, and on the floor I explain faults and fixes to operations leads in plain terms so they can decide whether to run, slow down, or stop a line.

## Data Structures and Algorithms

Enhancement Two shows outcome 3, designing and evaluating solutions using algorithmic principles and managing trade-offs. Finding one animal by its ID used the table's column filter, a linear O(n) search that can take up to 10,000 checks. I added a binary search by animal ID, which is O(log n) and needs at most 14 checks. It is like finding a tote on a long conveyor line when the totes are in order by number: check the middle, and I know which half to walk.

The main trade-off was the sort, since binary search needs sorted data, so I sorted once and kept the sorted lists. I compared it with the linear search and with MongoDB, with and without an index on animal ID, accounting for the sorting overhead, the time it takes to talk to the database, and whether the data is still current. The index is the better tool when the data lives in the database and can change, while a binary search on a kept sorted list fits data already loaded in memory. That sorted list goes out of date if the database changes, so for the final ePortfolio I added automatic cache invalidation, as Professor Sanford suggested. Every successful create, update, or delete marks the cached list as stale, and the next search rebuilds it, so the dashboard no longer needs a restart. A cached list also expires after five minutes to catch changes made by another program. The trade-off is that the first search after a write pays for the read and the sort again.

## Software Engineering and Databases

In Enhancement One, the weaknesses were a login written in the source in two places, errors that were only printed, and a map that used column positions. I moved the login into an environment variable, with a clear error if it is missing, like an interlock that will not let a line start without its permissive. I replaced the print statements with logging, like an HMI alarm history compared with a light that only blinks while the fault is active, and changed the map to use named columns, like tag names instead of hardcoded I/O slot numbers. For the final ePortfolio, I added the automated tests Professor Sanford suggested. My test file has 25 unittest tests that cover each CRUD method, the bad inputs it must refuse, the binary search, and the cache invalidation. The database tests run against a separate aac_test database and clean up after themselves, and the last test confirms the real collection still has 10,000 records. It is like proving a new routine on a bench rack before it goes on the live line. All 25 tests pass.

In Enhancement Three, the rescue filters had no index, so each query read all 10,000 documents. I built one compound index ordered by MongoDB's ESR guideline. Afterward, explain() showed an index scan, and documents examined dropped from 10,000 to only the matching records, such as 17 for Water Rescue. This supports outcome 4, using well-founded techniques, skills, and tools.

## Security

Outcome 5, a security mindset, shows in Enhancements One and Three. I removed the database login from both source files and kept it out of the logs. In Enhancement Three, I addressed least privilege, because there was one login with full read and write access. I created aac_read, with read access, for the dashboard, and aac_admin, with read and write access, for changes, and tightened input validation so update and delete require a specific animal ID.

There is one limit I need to be clear about. Least privilege is enforced in the application layer, where the AnimalShelter class refuses writes on the read connection. At Milestone Four, access control was not enabled on my local MongoDB server, so the server did not enforce the new roles. Application-level restrictions alone cannot prevent unauthorized access. In controls terms, a software interlock is not the same as the lockout on the panel. For the final ePortfolio, I added the lockout: on December 13, 2026, I created an administrator login with the root role, turned on MongoDB authorization, and restarted the MongoDB service. I then checked it. An unauthenticated read was rejected by the server, `aac_read` could still count the 10,000 records but its insert was rejected, `aac_admin` could insert and delete a test document, and the count stayed at 10,000. Now both layers protect the data.

I have used the same mindset outside this artifact. In CS 465, the admin side of Travlr required a login, stored passwords as salted hashes, and checked a JSON Web Token on every protected request. At work, lockout/tagout is a security mindset for physical energy: nobody trusts a switch alone when a lock can make it certain.

## How the Artifacts Fit Together

The code review is the starting point, and each enhancement built on the last, so the final version carries all three, plus the automated tests and cache invalidation added from Professor Sanford's feedback. Outcome 1 is shown through the code review, feedback, and my mentoring, and outcome 2 through the video, narratives, comments, and visuals. Outcome 3 is shown through the binary search, outcome 4 through logging, explain(), and indexes, and outcome 5 through the security work, with MongoDB authorization enabled and verified on the server. I finish knowing the machines and able to read, improve, and explain the software and data behind them.

## Where Each Course Outcome Is Shown

| Course outcome | Where to see it |
|---|---|
| 1. Build collaborative environments that support organizational decision making | [Code Review](/code-review/), the feedback sections on each enhancement page, and my mentoring and warranty-claim work described above |
| 2. Deliver professional oral, written, and visual communication | The code review video, the narratives on every page, code comments, the dashboard, the flowchart, and the comparison charts |
| 3. Design and evaluate computing solutions using algorithmic principles and manage trade-offs | [Algorithms and Data Structures](/algorithms/) and the cache invalidation in [Final Code and Tests](/final-code/) |
| 4. Use well-founded techniques, skills, and tools to deliver value | [Software Design and Engineering](/software-design/), [Databases](/databases/), and the automated tests in [Final Code and Tests](/final-code/) |
| 5. Develop a security mindset | [Software Design and Engineering](/software-design/) and [Databases](/databases/) |
