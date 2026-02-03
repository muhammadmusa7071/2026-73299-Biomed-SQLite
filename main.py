import sqlite3

def main():
    # --- TASK 1a: Connect to database ---
    # Connects to (or creates) the database file [cite: 44]
    conn = sqlite3.connect('biomed_study.db')
    cursor = conn.cursor()
    
    # Enable foreign key support (crucial for ON DELETE CASCADE)
    cursor.execute("PRAGMA foreign_keys = ON;")

    # --- TASK 1b: Create Tables ---
    # 1. Patients Table [cite: 7-17]
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        age INTEGER CHECK(age >= 18 AND age <= 90),
        gender TEXT CHECK(gender IN ('Male', 'Female', 'Other')),
        enrollment_date TEXT NOT NULL
    );
    """)

    # 2. Clinical Visits Table [cite: 18-32]
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Clinical_Visits (
        visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        visit_date TEXT NOT NULL,
        systolic_bp INTEGER,
        diastolic_bp INTEGER,
        blood_glucose_mmol_L REAL,
        notes TEXT,
        FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE
    );
    """)

    # 3. Samples Table [cite: 33-41]
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Samples (
        sample_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        collection_date TEXT NOT NULL,
        sample_type TEXT CHECK(sample_type IN ('Blood', 'Serum', 'Plasma', 'Urine')),
        storage_location TEXT,
        FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE
    );
    """)
    
    print("Tables created successfully.\n" + "-"*40)

    # --- TASK 2a: Create (Insert Data) ---
    # Insert 3 Patients [cite: 47]
    patients_data = [
        ('John Doe', 45, 'Male', '2023-01-15'),
        ('Jane Smith', 32, 'Female', '2023-02-10'),
        ('Alice Brown', 29, 'Other', '2023-03-05')
    ]
    cursor.executemany("INSERT INTO Patients (full_name, age, gender, enrollment_date) VALUES (?, ?, ?, ?)", patients_data)

    # Insert 4 Clinical Visits (distributed across patients) [cite: 47]
    # Note: We assume IDs 1, 2, 3 were generated above.
    visits_data = [
        (1, '2023-01-20', 120, 80, 5.5, 'Routine checkup'),
        (1, '2023-02-20', 145, 90, 5.8, 'High BP observed'), # High BP case
        (2, '2023-02-15', 110, 70, 4.9, 'Normal'),
        (3, '2023-03-10', 130, 85, 5.1, 'Initial visit')
    ]
    cursor.executemany("""
        INSERT INTO Clinical_Visits (patient_id, visit_date, systolic_bp, diastolic_bp, blood_glucose_mmol_L, notes) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, visits_data)

    # Insert 5 Samples [cite: 47]
    samples_data = [
        (1, '2023-01-20', 'Blood', 'Fridge A-01'),
        (1, '2023-02-20', 'Urine', 'Fridge A-02'),
        (2, '2023-02-15', 'Serum', 'Biobank Rack 1'),
        (3, '2023-03-10', 'Plasma', 'Biobank Rack 2'),
        (3, '2023-03-10', 'Blood', 'Fridge B-05')
    ]
    cursor.executemany("""
        INSERT INTO Samples (patient_id, collection_date, sample_type, storage_location) 
        VALUES (?, ?, ?, ?)
    """, samples_data)
    
    conn.commit()
    print("Data inserted successfully.\n" + "-"*40)

    # --- TASK 2b: Read (Queries) ---
    print("QUERY 1: List all patients with age and enrollment date [cite: 49]")
    cursor.execute("SELECT full_name, age, enrollment_date FROM Patients")
    for row in cursor.fetchall():
        print(row)
    print()

    print("QUERY 2: Show all visits for 'John Doe' (using JOIN) [cite: 50]")
    cursor.execute("""
        SELECT Patients.full_name, Clinical_Visits.visit_date, Clinical_Visits.notes 
        FROM Clinical_Visits 
        JOIN Patients ON Clinical_Visits.patient_id = Patients.patient_id 
        WHERE Patients.full_name = ?
    """, ('John Doe',))
    for row in cursor.fetchall():
        print(row)
    print()

    print("QUERY 3: Patients with Systolic BP > 140 [cite: 51]")
    cursor.execute("""
        SELECT DISTINCT Patients.full_name 
        FROM Patients 
        JOIN Clinical_Visits ON Patients.patient_id = Clinical_Visits.patient_id 
        WHERE Clinical_Visits.systolic_bp > 140
    """)
    for row in cursor.fetchall():
        print(row)
    print("-" * 40)

    # --- TASK 2c: Update ---
    # Change storage_location of one sample 
    print("UPDATING: Changing storage location for Sample ID 1...")
    cursor.execute("UPDATE Samples SET storage_location = ? WHERE sample_id = ?", ('Freezer Z-99', 1))
    conn.commit()
    
    # Verify Update
    cursor.execute("SELECT sample_id, storage_location FROM Samples WHERE sample_id = 1")
    print("New Location:", cursor.fetchone())
    print("-" * 40)

    # --- TASK 2d: Delete ---
    # Delete one patient (Cascading delete should remove visits/samples) 
    print("DELETING: removing Patient 'Alice Brown' (ID 3)...")
    cursor.execute("DELETE FROM Patients WHERE full_name = ?", ('Alice Brown',))
    conn.commit()

    # Verify Cascade Delete
    cursor.execute("SELECT count(*) FROM Samples WHERE patient_id = 3")
    count_samples = cursor.fetchone()[0]
    print(f"Samples remaining for Alice (should be 0): {count_samples}")
    print("-" * 40)

    conn.close()
    print("Database connection closed. Script finished.")

if __name__ == "__main__":
    main()