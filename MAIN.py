import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.graphics.barcode import code128

def draw_single_label(c, row, y_offset, page_width):
    """Draws a single AWIPL compliant label at a specific vertical offset."""
    margin_x = 0.2 * inch
    
    # Extract data, converting to strings
    title = f"Title: {str(row['Title'])}"
    asin_id = f"ASIN ID: {str(row['ASIN'])}"
    qty = f"QTY: {str(row['QTY'])}"
    mrp = f"MRP: {str(row['MRP'])}"
    raw_asin = str(row['ASIN'])

    c.setFont("Helvetica", 9)
    
    # 1. Draw Title (Truncate to 45 characters to avoid spilling off the edge)
    c.drawString(margin_x, y_offset + 2.1 * inch, title[:45])
    
    # 2. Draw ASIN ID
    c.drawString(margin_x, y_offset + 1.85 * inch, asin_id)
    
    # 3. Generate and Draw Barcode
    # Code128 is a standard, robust barcode format for alphanumeric ASINs
    barcode = code128.Code128(raw_asin, barHeight=0.6 * inch, barWidth=1.2)
    barcode.drawOn(c, margin_x, y_offset + 1.1 * inch)
    
    # 4. Draw Human-Readable ASIN below barcode (centered approx)
    c.setFont("Helvetica", 8)
    c.drawCentredString(page_width / 2, y_offset + 0.95 * inch, raw_asin)
    
    # 5. Draw QTY and MRP
    c.setFont("Helvetica", 9)
    c.drawString(margin_x, y_offset + 0.6 * inch, qty)
    c.drawString(margin_x, y_offset + 0.35 * inch, mrp)

def create_barcode_pdf(excel_path, output_pdf):
    # Load Excel data
    try:
        df = pd.read_excel(excel_path)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return

    # Define page dimensions (3x5 inches)
    page_width = 3 * inch
    page_height = 5 * inch
    
    # Initialize PDF canvas
    c = canvas.Canvas(output_pdf, pagesize=(page_width, page_height))
    
    # Iterate through the data in chunks of 2
    for i in range(0, len(df), 2):
        
        # --- Top Label ---
        draw_single_label(c, df.iloc[i], y_offset=2.5 * inch, page_width=page_width)
        
        # --- Middle Cut Line ---
        c.setDash(4, 4) # 4 points on, 4 points off
        c.setLineWidth(0.5)
        c.line(0, 2.5 * inch, page_width, 2.5 * inch)
        c.setDash() # Reset dash for next drawing operations
        
        # --- Bottom Label ---
        # Check if there is a second item available for the bottom half
        if i + 1 < len(df):
            draw_single_label(c, df.iloc[i+1], y_offset=0, page_width=page_width)
        
        # Finalize the current 3x5 page and create a new one if more data exists
        c.showPage()
        
    c.save()
    print(f"Success! Labels generated and saved to {output_pdf}")

if __name__ == "__main__":
    input_file = "label_data.xlsx"
    output_file = "AWIPL_Printable_Labels.pdf"
    create_barcode_pdf(input_file, output_file)