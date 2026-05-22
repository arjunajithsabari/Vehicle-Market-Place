import MySQLdb
import MySQLdb.cursors

conn = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="",
    db="autovault"
)

cur = conn.cursor(MySQLdb.cursors.DictCursor)

# Check for duplicate vehicles
cur.execute("""
    SELECT brand, model, year, COUNT(*) as count 
    FROM vehicles 
    GROUP BY brand, model, year 
    HAVING count > 1
""")

duplicates = cur.fetchall()
if duplicates:
    print("Found duplicate vehicles:")
    for dup in duplicates:
        print(f"  {dup['brand']} {dup['model']} ({dup['year']}) - appears {dup['count']} times")
    
    # Remove duplicates - keep only first ID
    print("\nRemoving duplicates...")
    cur.execute("""
        DELETE FROM vehicles 
        WHERE id NOT IN (
            SELECT MIN(id) FROM vehicles 
            GROUP BY brand, model, year
        )
    """)
    conn.commit()
    print(f"Deleted {cur.rowcount} duplicate records")
else:
    print("No duplicates found")

# Show total vehicles
cur.execute("SELECT COUNT(*) as count FROM vehicles")
result = cur.fetchone()
print(f"\nTotal vehicles now: {result['count']}")

cur.close()
conn.close()
