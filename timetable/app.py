import os
import io
from flask import Flask, render_template, request, send_file, jsonify

app = Flask(__name__)

def generate_pdf(faculty_name, grid_data):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    buffer = io.BytesIO()
    
    # 792 x 612 landscape letter
    # Margins: 36 points (0.5 inch)
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=landscape(letter),
        rightMargin=36, 
        leftMargin=36, 
        topMargin=36, 
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=14,
        alignment=TA_LEFT
    )
    
    cell_header_style = ParagraphStyle(
        'CellHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        alignment=TA_CENTER
    )
    
    cell_time_style = ParagraphStyle(
        'CellTime',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=11,
        alignment=TA_CENTER
    )
    
    cell_text_style = ParagraphStyle(
        'CellText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        alignment=TA_CENTER
    )
    
    story = []
    
    # Add Faculty Name Header
    header_text = f"Name of the Faculty: {faculty_name.upper()}" if faculty_name else "Name of the Faculty: "
    story.append(Paragraph(header_text, title_style))
    story.append(Spacer(1, 12))
    
    # Build Table Data
    # 9 rows total:
    # Row 0: D/H | 1 | 2 | 3 | 4 | 5 | 6 | 7
    # Row 1: 1st Year (spans 1-2) | 9:15-10:05 | 10:05-10:55 | 11:05-11:55 | 11:55-12:45 | 1:25-2:15 | 2:15-3:05 | 3:05-3:50
    # Row 2: [spanned] | 9:15-10:10 | 10:10-11:05 | 11:05-12:00 | 12:40-1:40 | 1:40-2:40 | 2:50-3:50 | ----
    # Row 3: MON | periods...
    # Row 4: TUE | periods...
    # Row 5: WED | periods...
    # Row 6: THU | periods...
    # Row 7: FRI | periods...
    # Row 8: SAT | periods...
    
    table_data = []
    
    # Row 0
    table_data.append([
        Paragraph("D/H", cell_header_style),
        Paragraph("1", cell_header_style),
        Paragraph("2", cell_header_style),
        Paragraph("3", cell_header_style),
        Paragraph("4", cell_header_style),
        Paragraph("5", cell_header_style),
        Paragraph("6", cell_header_style),
        Paragraph("7", cell_header_style),
    ])
    
    # Row 1
    table_data.append([
        Paragraph("1st<br/>Year", cell_header_style),
        Paragraph("9:15-10:05", cell_time_style),
        Paragraph("10:05-10:55", cell_time_style),
        Paragraph("11:05-11:55", cell_time_style),
        Paragraph("11:55-12:45", cell_time_style),
        Paragraph("1:25-2:15", cell_time_style),
        Paragraph("2:15-3:05", cell_time_style),
        Paragraph("3:05-3:50", cell_time_style),
    ])
    
    # Row 2
    table_data.append([
        "",  # Spanned by Row 1 Col 0
        Paragraph("9:15-10:10", cell_time_style),
        Paragraph("10:10-11:05", cell_time_style),
        Paragraph("11:05-12:00", cell_time_style),
        Paragraph("12:40-1:40", cell_time_style),
        Paragraph("1:40-2:40", cell_time_style),
        Paragraph("2:50-3:50", cell_time_style),
        Paragraph("----", cell_time_style),
    ])
    
    t_style = [
        # Spans
        ('SPAN', (0, 1), (0, 2)), # Span 1st Year vertically
        
        # Grid layout
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Padding
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        # Column 0 background
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8f9fa')),
        # Timings and periods rows background
        ('BACKGROUND', (1, 0), (-1, 2), colors.HexColor('#f8f9fa')),
    ]
    
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT"]
    
    for day_idx, day in enumerate(days):
        row_cells = [Paragraph(day, cell_header_style)]
        row_data = grid_data.get(day, [])
        
        current_col = 1
        for cell in row_data:
            colspan = cell.get('colspan', 1)
            subject = cell.get('subject', '').strip()
            color = cell.get('color', '#000000')
            is_lab = cell.get('isLab', False)
            
            # Format text
            if subject:
                if is_lab and colspan > 1:
                    # Replace spaces with non-breaking spaces or just draw standard arrows
                    formatted_text = f"&larr;-----{subject.replace(' ', '&nbsp;')}-----&rarr;"
                else:
                    formatted_text = subject
                
                # Wrap with HTML font tag
                p_text = f'<font color="{color}">{formatted_text}</font>'
            else:
                p_text = ""
                
            row_cells.append(Paragraph(p_text, cell_text_style))
            
            # Add spans if colspan > 1
            if colspan > 1:
                t_row_idx = day_idx + 3
                t_style.append(('SPAN', (current_col, t_row_idx), (current_col + colspan - 1, t_row_idx)))
                
                for _ in range(colspan - 1):
                    row_cells.append("")
                    
            current_col += colspan
            
        while len(row_cells) < 8:
            row_cells.append("")
            
        table_data.append(row_cells)
        
    col_widths = [60] + [94] * 7
    
    timetable_table = Table(table_data, colWidths=col_widths)
    timetable_table.setStyle(TableStyle(t_style))
    
    story.append(timetable_table)
    
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

def generate_docx(faculty_name, grid_data):
    import docx
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    doc = docx.Document()
    
    # Set orientation to landscape
    section = doc.sections[0]
    new_width, new_height = section.page_height, section.page_width
    section.page_width = new_width
    section.page_height = new_height
    
    # Margins: 0.5 inch
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
    
    # Add Faculty Name Header
    header_para = doc.add_paragraph()
    header_run = header_para.add_run(f"Name of the Faculty: {faculty_name.upper()}" if faculty_name else "Name of the Faculty: ")
    header_run.bold = True
    header_run.font.size = Pt(12)
    header_run.font.name = 'Arial'
    
    # Add Table
    table = doc.add_table(rows=9, cols=8)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    
    def set_cell_background(cell, fill_hex):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), fill_hex)
        tcPr.append(shd)

    def style_cell(cell, text, bold=False, font_size=10, color_hex=None, alignment=WD_ALIGN_PARAGRAPH.CENTER, bg_hex=None):
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = alignment
        
        # Add spacing before/after to simulate padding
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        
        run = p.add_run(text)
        run.bold = bold
        run.font.size = Pt(font_size)
        run.font.name = 'Arial'
        
        if color_hex:
            hex_str = color_hex.lstrip('#')
            if len(hex_str) == 6:
                r = int(hex_str[0:2], 16)
                g = int(hex_str[2:4], 16)
                b = int(hex_str[4:6], 16)
                run.font.color.rgb = RGBColor(r, g, b)
                
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        
        if bg_hex:
            set_cell_background(cell, bg_hex)

    # Row 0 Headers
    headers = ["D/H", "1", "2", "3", "4", "5", "6", "7"]
    for c, h in enumerate(headers):
        style_cell(table.cell(0, c), h, bold=True, font_size=10, bg_hex="F8F9FA")
        
    # Row 1 and 2
    style_cell(table.cell(1, 0), "1st\nYear", bold=True, font_size=10, bg_hex="F8F9FA")
    table.cell(1, 0).merge(table.cell(2, 0))
    
    times_row1 = ["9:15-10:05", "10:05-10:55", "11:05-11:55", "11:55-12:45", "1:25-2:15", "2:15-3:05", "3:05-3:50"]
    times_row2 = ["9:15-10:10", "10:10-11:05", "11:05-12:00", "12:40-1:40", "1:40-2:40", "2:50-3:50", "----"]
    
    for c in range(1, 8):
        style_cell(table.cell(1, c), times_row1[c-1], bold=False, font_size=9, bg_hex="F8F9FA")
        style_cell(table.cell(2, c), times_row2[c-1], bold=False, font_size=9, bg_hex="F8F9FA")
        
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT"]
    
    for d_idx, day in enumerate(days):
        row_idx = d_idx + 3
        style_cell(table.cell(row_idx, 0), day, bold=True, font_size=10, bg_hex="F8F9FA")
        
        row_data = grid_data.get(day, [])
        
        current_col = 1
        for cell in row_data:
            colspan = cell.get('colspan', 1)
            subject = cell.get('subject', '').strip()
            color = cell.get('color', '#000000')
            is_lab = cell.get('isLab', False)
            
            target_cell = table.cell(row_idx, current_col)
            
            if colspan > 1:
                end_cell = table.cell(row_idx, current_col + colspan - 1)
                target_cell.merge(end_cell)
                
            if subject:
                if is_lab and colspan > 1:
                    formatted_text = f"←-----{subject}-----→"
                else:
                    formatted_text = subject
                style_cell(target_cell, formatted_text, bold=True, font_size=10, color_hex=color)
            else:
                style_cell(target_cell, "", bold=False, font_size=10)
                
            current_col += colspan
            
    # Apply widths
    col_widths = [Inches(0.8)] + [Inches(1.31)] * 7
    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width
            
    buffer = io.BytesIO()
    doc.save(buffer)
    file_bytes = buffer.getvalue()
    buffer.close()
    return file_bytes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        faculty_name = data.get('faculty_name', '').strip()
        grid_data = data.get('grid_data', {})
        export_format = data.get('format', 'pdf')
        
        if export_format == 'pdf':
            file_data = generate_pdf(faculty_name, grid_data)
            filename = f"Timetable_{faculty_name.replace(' ', '_') or 'Faculty'}.pdf"
            mimetype = 'application/pdf'
        elif export_format == 'docx':
            file_data = generate_docx(faculty_name, grid_data)
            filename = f"Timetable_{faculty_name.replace(' ', '_') or 'Faculty'}.docx"
            mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        else:
            return jsonify({"error": "Invalid format"}), 400
            
        return send_file(
            io.BytesIO(file_data),
            as_attachment=True,
            download_name=filename,
            mimetype=mimetype
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Running on port 5000 by default
    app.run(host='0.0.0.0', port=5000, debug=True)
