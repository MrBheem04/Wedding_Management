from app import app, db
import sqlalchemy

with app.app_context(), open('db_report.txt', 'w') as f:
    try:
        inspector = sqlalchemy.inspect(db.engine)
        tables = inspector.get_table_names()
        f.write(f"Tables: {tables}\n")
        for table in tables:
            columns = [c['name'] for c in inspector.get_columns(table)]
            f.write(f"Columns in {table}: {columns}\n")
        f.write("Report finished.\n")
    except Exception as e:
        f.write(f"Error inspecting tables: {e}\n")
print("Diagnostics written to db_report.txt.")
