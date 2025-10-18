"""
ui_excel.py
Excel Export Module for TBMS - FIXED DATE EXPORT
"""
import os
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from datetime import datetime
from tkinter import filedialog, messagebox

def create_styles():
    thin = Side(border_style="thin", color="000000")
    border_all = Border(left=thin, right=thin, top=thin, bottom=thin)
    styles = {
        "header_fill": PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid"),
        "alt_fill": PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"),
        "header_font": Font(bold=True, color="FFFFFF", size=11),
        "data_font": Font(size=10, color="000000"),
        "title_font": Font(bold=True, size=16),
        "subtitle_font": Font(bold=True, size=14),
        "total_font": Font(bold=True, size=10),
        "align_center": Alignment(horizontal="center", vertical="center"),
        "align_left": Alignment(horizontal="left", vertical="center"),
        "align_right": Alignment(horizontal="right", vertical="center"),
        "border_all": border_all,
    }
    return styles

def export_bill_to_excel(bill_header: dict, items: list[dict], logo_path: str = "logo.png",
                         selected_month: int = None, selected_year: int = None) -> str:
    """
    Export bill to Excel with Date column included.
    """
    if not items:
        messagebox.showerror("Error", "No items to export.")
        return ""

    try:
        bill_from = bill_header.get("bill_from", "")
        bill_to = bill_header.get("bill_to", "")
        company_name = bill_header.get("company_name", "Company")
        default_filename = f"Bill_{company_name}_{bill_from}_to_{bill_to}.xlsx"

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile=default_filename,
            filetypes=[("Excel Files", "*.xlsx")],
            title="Save Excel Report"
        )
        if not filepath:
            return ""

        wb = Workbook()
        ws = wb.active
        ws.title = "Truck Bill"
        styles = create_styles()

        ws.column_dimensions['A'].width = 20

        # Add logo
        if os.path.exists(logo_path):
            try:
                img = Image(logo_path)
                img.height = 120
                img.width = 100
                ws.add_image(img, "A1")
                for r in range(1, 10):
                    ws.row_dimensions[r].height = 20
            except Exception:
                pass

        # Company info
        ws.merge_cells("B3:M3")
        ws["B3"] = company_name
        ws["B3"].font = styles["title_font"]
        ws["B3"].alignment = styles["align_center"]

        ws.merge_cells("B4:M4")
        ws["B4"] = "We provide transportation solutions for companies countrywide"
        ws["B4"].font = styles["subtitle_font"]
        ws["B4"].alignment = styles["align_center"]

        ws.merge_cells("B5:M5")
        ws["B5"] = "Proprietor Waheed Khan Contact no 0345 6158865"
        ws["B5"].font = styles["data_font"]
        ws["B5"].alignment = styles["align_center"]

        # Bill period
        ws.merge_cells("B7:M7")
        ws["B7"] = f"Bill From {bill_from} to {bill_to}"
        ws["B7"].font = styles["header_font"]
        ws["B7"].alignment = styles["align_center"]

        # ✅ Headers WITH Date column
        start_row = 9
        headers = ["Date", "Truck #", "Location", "D.C#", "Item type/Size", "Pkag Qty", "Weight", 
                   "Rate", "Freight in Rs.", "SRB TAX 15%", "TOTAL"]
        for col_num, col_name in enumerate(headers, 2):
            cell = ws.cell(row=start_row, column=col_num, value=col_name)
            cell.font = styles["header_font"]
            cell.fill = styles["header_fill"]
            cell.alignment = styles["align_center"]
            cell.border = styles["border_all"]

        # ✅ Sort items by date in ascending order before export
        def parse_date_for_sort(item):
            """Parse date for sorting, handles both DD/MM/YYYY and YYYY-MM-DD formats"""
            date_value = item.get("date", item.get("entry_date", ""))
            try:
                # Try YYYY-MM-DD format first
                if "-" in str(date_value):
                    return datetime.strptime(str(date_value), "%Y-%m-%d")
                # Try DD/MM/YYYY format
                elif "/" in str(date_value):
                    return datetime.strptime(str(date_value), "%d/%m/%Y")
            except:
                return datetime.min  # Put invalid dates at the beginning
            return datetime.min
        
        # Sort items by date
        sorted_items = sorted(items, key=parse_date_for_sort)
        
        # ✅ Data rows WITH date field
        data_start_row = start_row + 1
        for i, item in enumerate(sorted_items):
            row_index = data_start_row + i
            
            # Get date from item (handles both 'date' and 'entry_date' keys)
            date_value = item.get("date", item.get("entry_date", ""))
            
            # If date is in YYYY-MM-DD format, convert to DD/MM/YYYY
            if date_value and "-" in str(date_value):
                try:
                    dt = datetime.strptime(str(date_value), "%Y-%m-%d")
                    date_value = dt.strftime("%d/%m/%Y")
                except:
                    pass  # Keep original if conversion fails
            
            data = [
                date_value,  # ✅ Date column restored
                item.get("truck_no", ""),
                item.get("location", ""),
                item.get("dc_no", ""),
                item.get("item_name", ""),
                item.get("quantity", 0),
                item.get("weight", 0.0),
                item.get("rate", 0.0),
                item.get("freight", 0.0),
                item.get("srb_tax", 0.0),
                item.get("total", 0.0)
            ]

            for col_num, value in enumerate(data, 2):
                cell = ws.cell(row=row_index, column=col_num, value=value)
                cell.font = styles["data_font"]
                cell.border = styles["border_all"]

                # Alignment based on column
                if col_num == 2:  # Date - center
                    cell.alignment = styles["align_center"]
                elif col_num in [3, 5]:  # Truck#, Location - center
                    cell.alignment = styles["align_center"]
                elif col_num in [4, 6]:  # DC#, Item - left
                    cell.alignment = styles["align_left"]
                else:  # Numbers - right
                    cell.alignment = styles["align_right"]

                # Alternating row colors
                if i % 2 == 1:
                    cell.fill = styles["alt_fill"]

        # ✅ Total row (adjusted for Date column)
        total_row = data_start_row + len(items)
        ws.merge_cells(f"B{total_row}:I{total_row}")
        total_cell = ws[f"B{total_row}"]
        total_cell.value = "TOTAL"
        total_cell.font = styles["total_font"]
        total_cell.alignment = styles["align_right"]
        total_cell.border = styles["border_all"]

        # Apply borders to merged cells
        for col in range(2, 10):
            ws.cell(row=total_row, column=col).border = styles["border_all"]

        # Sum formulas for Freight, Tax, Total (columns 11, 12, 13)
        for col_index in [11, 12, 13]:
            col_letter = get_column_letter(col_index)
            cell = ws.cell(row=total_row, column=col_index)
            cell.value = f"=SUM({col_letter}{data_start_row}:{col_letter}{total_row - 1})"
            cell.font = styles["total_font"]
            cell.border = styles["border_all"]
            cell.alignment = styles["align_right"]

        # ✅ Column widths (including Date column)
        widths = [12, 15, 10, 10, 20, 6, 10, 10, 12, 12, 12]
        for i, w in enumerate(widths, start=2):
            ws.column_dimensions[get_column_letter(i)].width = w

        wb.save(filepath)
        messagebox.showinfo("Success", f"Bill exported successfully to:\n{filepath}")
        return filepath

    except PermissionError:
        messagebox.showerror("Error", "Cannot save file. Please close the Excel file if it's open.")
        return ""
    except Exception as e:
        messagebox.showerror("Error", f"Failed to export: {str(e)}")
        return ""