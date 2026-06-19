from datetime import datetime


#TASK DATA

tasks = [
    {
        "name": "Assignment",
        "priority": 1,
        "deadline": "2026-06-20"
    },
    {
        "name": "Project",
        "priority": 2,
        "deadline": "2026-06-22"
    },
    {
        "name": "Presentation",
        "priority": 1,
        "deadline": "2026-06-21"
    },
    {
        "name": "Report",
        "priority": 3,
        "deadline": "2026-06-25"
    }
]

# PARSE DATES

for task in tasks:
    task["deadline"] = datetime.strptime(
        task["deadline"],
        "%Y-%m-%d"
    )

# TEST OUTPUT 

for task in tasks:
    print(task)