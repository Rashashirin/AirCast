from database import get_connection

try:
    with get_connection() as conn:
        with conn.cursor() as cur:

            # CREATE: Create a temporary test table
            cur.execute("""
                CREATE TEMP TABLE crud_test (
                    id SERIAL PRIMARY KEY,
                    message VARCHAR(100)
                );
            """)

            # INSERT: Add a test record
            cur.execute("""
                INSERT INTO crud_test (message)
                VALUES (%s)
                RETURNING id;
            """, ("AirCast database test",))

            record_id = cur.fetchone()[0]
            print("CREATE: Record inserted.")

            # READ: Retrieve the record
            cur.execute(
                "SELECT * FROM crud_test WHERE id = %s",
                (record_id,)
            )
            print("READ:", cur.fetchone())

            # UPDATE: Modify the record
            cur.execute("""
                UPDATE crud_test
                SET message = %s
                WHERE id = %s;
            """, ("AirCast CRUD test successful", record_id))

            print("UPDATE: Record updated.")

            # DELETE: Remove the record
            cur.execute(
                "DELETE FROM crud_test WHERE id = %s",
                (record_id,)
            )

            print("DELETE: Record deleted.")

    print("All CRUD operations completed successfully!")

except Exception as error:
    print("CRUD test failed:", error)