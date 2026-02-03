# Biomedical Data Management Database

## Description
This project implements a relational database for a biomedical research study using Python's `sqlite3`. It manages patient demographics, clinical visit records, and biological sample tracking.

## Database Schema
1. **Patients:** Stores ID, name, age, gender, and enrollment date.
2. **Clinical_Visits:** Tracks blood pressure, glucose, and notes per visit. Linked to Patients via Foreign Key.
3. **Samples:** Tracks biological samples (Blood, Serum, etc.) and storage locations. Linked to Patients via Foreign Key.

## How to Run
1. Ensure Python 3 is installed.
2. Run the script: `python main.py`
3. The database file `biomed_study.db` will be created automatically.
