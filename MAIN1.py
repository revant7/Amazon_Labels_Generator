import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.graphics.barcode import code128
from reportlab.pdfbase.pdfmetrics import stringWidth
import sys
import os

def draw_scaled_string(c, text, x, y, max_width, default_size=10, font="Helvetica"):
    """Calculates text width and shrinks font size if it exceeds max_width."""
    current_size = default_size
    text_width = stringWidth(text, font, current_size)
    
    # Scale down if the text is too wide for the printable area
    if text_width > max_width:
        current_size = default_size * (max_width / text_width)
        
    c.setFont(font, current_size)
    c.drawString(x, y, text)

def draw_single_label(c, row, y_offset, page_width):
    """Draws a single compliant label with safe margins."""
    # Increased hardware safe margin to 8mm to prevent the left-side cutoff
    margin_x = 8 * mm 
    max_content_width = page_width - (2 * margin_x)
    
    # Extract data, converting to strings
    title = f"Title: {str(row['Title'])}"
    asin_id = f"ASIN ID: {str(row['ASIN'])}"
    qty = f"QTY: {str(row['QTY'])}"
    mrp = f"MRP: {str(row['MRP'])}"
    raw_asin = str(row['ASIN'])
    
    # 1. Draw Title & ASIN ID (Auto-scaled)
    draw_scaled_string(c, title, margin_x, y_offset + 52 * mm, max_content_width)
    draw_scaled_string(c, asin_id, margin_x, y_offset + 45 * mm, max_content_width)
    
    # 2. Generate and Auto-scale Barcode
    barcode = code128.Code128(raw_asin, barHeight=15 * mm, barWidth=1.2)
    
    if barcode.width > max_content_width:
        scaling_factor = max_content_width / barcode.width
        barcode = code128.Code128(raw_asin, barHeight=15 * mm, barWidth=1.2 * scaling_factor)
        
    # Center the barcode horizontally based on its final scaled width
    barcode_x = margin_x + ((max_content_width - barcode.width) / 2)
    barcode.drawOn(c, barcode_x, y_offset + 25 * mm)
    
    # 3. Draw Human-Readable ASIN below barcode (Centered)
    c.setFont("Helvetica", 9)
    c.drawCentredString(page_width / 2, y_offset + 20 * mm, raw_asin)
    
    # 4. Draw QTY and MRP (Auto-scaled)
    draw_scaled_string(c, qty, margin_x, y_offset + 12 * mm, max_content_width)
    draw_scaled_string(c, mrp, margin_x, y_offset + 5 * mm, max_content_width)

def create_barcode_pdf(excel_path, output_pdf):
    # Load Excel data
    try:
        df = pd.read_excel(excel_path)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return

    # Define page dimensions based on the 75mm x 125mm roll size
    # Assuming width is 75mm and the height for TWO labels is 125mm
    page_width = 75 * mm
    page_height = 125 * mm
    
    c = canvas.Canvas(output_pdf, pagesize=(page_width, page_height))
    
    for i in range(0, len(df), 2):
        # --- Top Label ---
        # y_offset is exactly halfway up the 125mm page
        draw_single_label(c, df.iloc[i], y_offset=62.5 * mm, page_width=page_width)
        
        # --- Middle Cut Line ---
        c.setDash(2, 2)
        c.setLineWidth(0.5)
        c.line(0, 62.5 * mm, page_width, 62.5 * mm)
        c.setDash() 
        
        # --- Bottom Label ---
        if i + 1 < len(df):
            draw_single_label(c, df.iloc[i+1], y_offset=0, page_width=page_width)
        
        c.showPage()
        
    c.save()
    print(f"Success! Labels generated and saved to {output_pdf}")

if __name__ == "__main__":
    
    if getattr(sys, 'frozen', False):
        current_directory = os.path.dirname(sys.executable)
        input_file = os.path.join(current_directory, "label_data.xlsx")
        output_file = os.path.join(current_directory, "AWIPL_Printable_Labels_Fixed.pdf")
    else:
        input_file = "label_data.xlsx"
        output_file = "AWIPL_Printable_Labels_Fixed.pdf"

    create_barcode_pdf(input_file, output_file)