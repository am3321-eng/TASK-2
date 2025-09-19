# report.py
import sqlite3
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

def create_sample_db():
    """Create inventory.db with some sample data if it doesn't exist"""
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL,
            min_threshold REAL NOT NULL
        )
    """)
    # Insert some sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM inventory")
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ("Rice", 2500, "gram", 1000),
            ("Apples", 15, "pieces", 5),
            ("Milk", 1200, "milliliter", 500),
            ("Sugar", 800, "gram", 500),
        ]
        cursor.executemany("INSERT INTO inventory (name, quantity, unit, min_threshold) VALUES (?, ?, ?, ?)", sample_data)
        conn.commit()
    conn.close()

def export_report(filename="inventory_report.pdf"):
    """Generate PDF report from inventory.db"""
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, quantity, unit, min_threshold FROM inventory")
    data = cursor.fetchall()
    conn.close()

    # Prepare PDF
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title with date
    report_title = f"📦 Inventory Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    elements.append(Paragraph(report_title, styles['Title']))
    elements.append(Spacer(1, 12))

    # Table header
    table_data = [["Item", "Quantity", "Unit", "Min Threshold", "Status"]]

    for row in data:
        name, qty, unit, min_th = row
        status = "✅ OK"
        if qty <= min_th:
            status = "⚠️ Low Stock"
        table_data.append([name, f"{qty}", unit, f"{min_th}", status])

    # Create styled table
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightblue),
        ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,1), (-1,-1), colors.beige),
    ]))

    elements.append(table)
    doc.build(elements)

    print(f"✅ Report exported as {filename}")

if __name__ == "__main__":
    create_sample_db()
    export_report()
