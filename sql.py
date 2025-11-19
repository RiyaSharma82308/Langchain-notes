import sqlite3

# Connect to sqlite
connection = sqlite3.connect("student_genai.db")

# Create cursor
cursor = connection.cursor()

# Create table only if it doesn't exist
table_info = """
CREATE TABLE IF NOT EXISTS STUDENT_GENAI(
    NAME VARCHAR(25),
    CLASS VARCHAR(25),
    SECTION VARCHAR(25),
    MARKS INT
);
"""
cursor.execute(table_info)

# Insert records
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Raj','Java','A',90)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Shruthi','Python','B',80)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Riya','Python','C',92)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Pranshu','Instagram','D',82)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Eeshwar','Scam','A',100)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Sahana','Bharatnatyam','D',82)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Sweety','Bakar','A',100)")
cursor.execute("INSERT INTO STUDENT_GENAI VALUES('Thilak','Statistics','A',95)")

# Display records
print("The inserted records are")

data = cursor.execute("SELECT * FROM STUDENT_GENAI")

for row in data:
    print(row)

# Close connection
connection.commit()
connection.close()
