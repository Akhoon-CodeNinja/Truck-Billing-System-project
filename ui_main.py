"""
ui_main.py - COMPLETE FIX
Main Tkinter GUI for TBMS with Edit Row feature + Arrow Key Navigation
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime
import database
import utils
from ui_excel import export_bill_to_excel

class TBMSApp:
    def __init__(self, root, selected_month, selected_year, truck_number, rate):
        self.root = root
        self.rate = rate
        self.root.title("Truck Billing Management System - TBMS v1.0")
        self.root.geometry("1400x800")
        self.root.minsize(1200, 700)
        self.root.configure(bg="#F0F0F0")
        self.root.resizable(True, True)

        # ✅ Store month as number (1-12)
        if isinstance(selected_month, str):
            # Convert month name to number if string was passed
            months = ["January", "February", "March", "April", "May", "June",
                     "July", "August", "September", "October", "November", "December"]
            try:
                self.selected_month = months.index(selected_month) + 1
            except ValueError:
                self.selected_month = datetime.now().month
        else:
            self.selected_month = selected_month
            
        self.selected_year = selected_year
        self.truck_number = truck_number

        self.conn = database.get_connection()
        database.init_db()

        self.tax_rate = float(database.get_setting(self.conn, "tax_rate") or 0.15)
        self.company_name = database.get_setting(self.conn, "company_name") or "Haseeb & Sajawal Enterprises"
        self.entries = {}
        self.records = []

        self.total_freight = tk.DoubleVar(value=0.00)
        self.total_tax = tk.DoubleVar(value=0.00)
        self.total_amount = tk.DoubleVar(value=0.00)

        self.build_ui()
        self.prefill_fields()
        self.setup_arrow_navigation()  # ✅ NEW: Setup arrow key navigation

    def setup_arrow_navigation(self):
        """Setup arrow key navigation between input fields"""
        # Define the tab order for navigation
        self.input_order = [
            "day", "month", "year", "truck#", "location", 
            "d.c#", "item", "qty", "weight", "rate"
        ]
        
        for i, field_key in enumerate(self.input_order):
            widget = self.entries.get(field_key)
            if widget:
                # Bind Right Arrow to move forward
                widget.bind("<Right>", lambda e, idx=i: self.navigate_field(idx, 1))
                # Bind Left Arrow to move backward
                widget.bind("<Left>", lambda e, idx=i: self.navigate_field(idx, -1))
                # Also support Tab/Shift+Tab
                widget.bind("<Tab>", lambda e, idx=i: self.navigate_field(idx, 1))
                widget.bind("<Shift-Tab>", lambda e, idx=i: self.navigate_field(idx, -1))

    def navigate_field(self, current_idx, direction):
        """Navigate to next/previous field using arrow keys"""
        # Calculate next field index
        next_idx = current_idx + direction
        
        # Wrap around if at edges
        if next_idx < 0:
            next_idx = len(self.input_order) - 1
        elif next_idx >= len(self.input_order):
            next_idx = 0
        
        # Get the next widget and focus it
        next_field = self.input_order[next_idx]
        next_widget = self.entries.get(next_field)
        
        if next_widget:
            next_widget.focus_set()
            # For Entry widgets, select all text for easy replacement
            if isinstance(next_widget, tk.Entry):
                next_widget.select_range(0, tk.END)
        
        return "break"  # Prevent default behavior

    def go_back(self):
        """Close current TBMSApp window and return to dashboard (start_ui)."""
        if utils.ask_confirm("Return to Dashboard? Unsaved data will be lost."):
            self.root.destroy()
            root = tk.Tk()
            from start_ui import StartUI
            StartUI(root)
            root.mainloop() 

    def search_dc(self):
        """Search for a DC number in the bill table."""
        search_window = tk.Toplevel(self.root)
        search_window.title("Search DC Number")
        search_window.geometry("300x180")
        search_window.configure(bg="#FFFFFF")

        tk.Label(search_window, text="Enter DC Number:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=10)
        dc_var = tk.StringVar()
        tk.Entry(search_window, textvariable=dc_var, font=("Arial", 10)).pack(pady=5)

        def perform_search():
            dc_to_search = dc_var.get().strip()
            if not dc_to_search:
                utils.show_warning("Please enter a DC number.")
                return

            # Search in all records
            matches = [r for r in self.records if str(r.get("dc_no", "")).lower() == dc_to_search.lower()]

            if not matches:
                utils.show_info(f"No record found for DC: {dc_to_search}")
                return

            # Highlight matched rows in the table
            for item in self.table.get_children():
                self.table.item(item, tags=())  # remove old highlights

            for item in self.table.get_children():
                row_values = self.table.item(item, "values")
                if row_values and str(row_values[4]).lower() == dc_to_search.lower():  # DC column index 4
                    self.table.item(item, tags=("highlight",))

            self.table.tag_configure("highlight", background="#FFD700")
            utils.show_info(f"Found {len(matches)} record(s) for DC: {dc_to_search}")

        tk.Button(search_window, text="Search", bg="#13E013", fg="white",
                  font=("Arial", 10, "bold"), command=perform_search).pack(pady=10)

        tk.Button(search_window, text="Close", bg="#E74C3C", fg="white",
                  font=("Arial", 10, "bold"), command=search_window.destroy).pack(pady=5)


    def exit_app(self):
        if utils.ask_confirm("Are you sure you want to exit the application?"):
            self.root.quit()
            self.root.destroy()

    def build_ui(self):
        header_label = tk.Label(
            self.root,
            text=f"{self.company_name} - Truck Billing Management System",
            font=("Arial", 16, "bold"),
            bg="#4472C4",
            fg="white",
            pady=10
        )
        header_label.pack(fill="x")

        input_frame = tk.Frame(self.root, bg="white", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        labels = ["Day", "Month", "Year", "Truck#", "Location", "D.C#", "Item", "Qty", "Weight", "Rate"]
        for i, label in enumerate(labels):
            tk.Label(input_frame, text=label, bg="white", font=("Arial", 10)).grid(row=0, column=i, padx=5, pady=5)
            if label == "Day":
                day_cb = ttk.Combobox(input_frame, width=4, font=("Arial", 10), state="readonly")
                day_cb['values'] = [str(d) for d in range(1, 32)]
                day_cb.grid(row=1, column=i, padx=5, pady=5)
                self.entries["day"] = day_cb
            elif label == "Month":
                month_cb = ttk.Combobox(input_frame, width=6, font=("Arial", 10), state="readonly")
                month_cb['values'] = [str(m) for m in range(1, 13)]
                month_cb.grid(row=1, column=i, padx=5, pady=5)
                self.entries["month"] = month_cb
            elif label == "Year":
                current_year = datetime.now().year
                year_cb = ttk.Combobox(input_frame, width=6, font=("Arial", 10), state="readonly")
                year_cb['values'] = [str(y) for y in range(current_year-5, current_year+6)]
                year_cb.grid(row=1, column=i, padx=5, pady=5)
                self.entries["year"] = year_cb
            else:
                entry = tk.Entry(input_frame, width=12, font=("Arial", 10))
                entry.grid(row=1, column=i, padx=5, pady=5)

                if label == "Location":
                    entry.insert(0, "Karachi")
                    entry.config(state="readonly")

                self.entries[label.split()[0].lower()] = entry

        # --- Top Button Row (Centered) with Edit button ---
        top_btn_frame = tk.Frame(self.root, bg="#F0F0F0")
        top_btn_frame.pack(fill="x", padx=10, pady=5)

        center_frame = tk.Frame(top_btn_frame, bg="#F0F0F0")
        center_frame.pack(anchor="center")

        tk.Button(center_frame, text="Add Row", bg="#4472C4", fg="white", font=("Arial", 10, "bold"),
                  width=15, command=self.add_record).pack(side="left", padx=5)
        
        tk.Button(center_frame, text="Edit Row", bg="#F39C12", fg="white", font=("Arial", 10, "bold"),
                  width=15, command=self.edit_selected_row).pack(side="left", padx=5)
        
        tk.Button(center_frame, text="Delete Row", bg="#D9534F", fg="white", font=("Arial", 10, "bold"),
                  width=15, command=self.delete_selected).pack(side="left", padx=5)
        
        tk.Button(center_frame, text="Search DC", bg="#3498DB", fg="white",
                font=("Arial", 10, "bold"), command=self.search_dc).pack(side="left", padx=5)
   
        
        tk.Button(center_frame, text="Save Bill", bg="#5CB85C", fg="white", font=("Arial", 10, "bold"),
                  width=15, command=self.save_bill).pack(side="left", padx=5)

        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("S.No", "Date", "Truck#", "Location", "D.C#", "Item", "Qty", "Weight",
                   "Rate", "Freight", "Tax", "Total")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, anchor="center", width=100)
        self.table.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        vsb.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=vsb.set)

        # --- Bottom Buttons ---
        bottom_btn_frame = tk.Frame(self.root, bg="#E8E8E8")
        bottom_btn_frame.pack(fill="x", padx=10, pady=8)

        tk.Button(bottom_btn_frame, text="Clear All", bg="#D9534F", fg="white", font=("Arial", 10, "bold"),
                  width=12, command=self.clear_all).pack(side="left", padx=5)
        tk.Button(bottom_btn_frame, text="Export Bill", bg="#5BC0DE", fg="white", font=("Arial", 10, "bold"),
                  width=12, command=self.export_excel).pack(side="left", padx=5)
        tk.Button(bottom_btn_frame, text="Load Bill", bg="#4472C4", fg="white", font=("Arial", 10, "bold"),
                  width=12, command=self.load_bill).pack(side="left", padx=5)
        tk.Button(bottom_btn_frame, text="Delete Bill", bg="#E74C3C", fg="white",
                  font=("Arial", 10, "bold"), width=12, command=self.delete_bill).pack(side="left", padx=5)

        tk.Button(bottom_btn_frame, text="Back", bg="#F39C12", fg="white", font=("Arial", 10, "bold"),
                  width=12, command=self.go_back).pack(side="right", padx=5)
        tk.Button(bottom_btn_frame, text="Exit", bg="#C0392B", fg="white", font=("Arial", 10, "bold"),
                  width=12, command=self.exit_app).pack(side="right", padx=5)

        footer = tk.Frame(self.root, bg="#E8E8E8", height=40)
        footer.pack(fill="x", side="bottom")
        tk.Label(footer, textvariable=self.total_freight, bg="#E8E8E8", font=("Arial", 10, "bold")).pack(side="right", padx=20)
        tk.Label(footer, text="Total Freight:", bg="#E8E8E8", font=("Arial", 10, "bold")).pack(side="right")
        tk.Label(footer, textvariable=self.total_tax, bg="#E8E8E8", font=("Arial", 10, "bold")).pack(side="right", padx=20)
        tk.Label(footer, text="Total Tax:", bg="#E8E8E8", font=("Arial", 10, "bold")).pack(side="right")
        tk.Label(footer, textvariable=self.total_amount, bg="#E8E8E8", font=("Arial", 10, "bold")).pack(side="right", padx=20)
        tk.Label(footer, text="Grand Total:", bg="#E8E8E8", font=("Arial", 10, "bold")).pack(side="right")

    def edit_selected_row(self):
        """Edit the selected row in the table"""
        selected = self.table.selection()
        if not selected:
            utils.show_warning("Please select a row to edit.")
            return
        
        item = self.table.item(selected[0])
        values = item['values']
        index = self.table.index(selected[0])
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Record")
        edit_window.geometry("500x600")
        edit_window.resizable(False, False)
        edit_window.configure(bg="#FFFFFF")
        edit_window.grab_set()
        
        tk.Label(edit_window, text="Edit Record", font=("Arial", 14, "bold"), 
                 bg="#FFFFFF", fg="#4472C4").pack(pady=10)
        
        input_frame = tk.Frame(edit_window, bg="#FFFFFF")
        input_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        fields = {
            "Date (DD/MM/YYYY)": values[1],
            "Truck#": values[2],
            "Location": values[3],
            "D.C#": values[4],
            "Item": values[5],
            "Quantity": values[6],
            "Weight": values[7],
            "Rate": values[8]
        }
        
        entries = {}
        row_num = 0
        
        for label_text, value in fields.items():
            tk.Label(input_frame, text=label_text, font=("Arial", 10, "bold"), 
                    bg="#FFFFFF", anchor="w").grid(row=row_num, column=0, sticky="w", pady=8, padx=5)
            
            entry = tk.Entry(input_frame, font=("Arial", 10), width=30)
            entry.insert(0, str(value))
            entry.grid(row=row_num, column=1, pady=8, padx=5)
            
            if label_text == "Location":
                entry.config(state="readonly")
            
            entries[label_text] = entry
            row_num += 1
        
        def save_changes():
            try:
                date_str = entries["Date (DD/MM/YYYY)"].get().strip()
                truck_no = entries["Truck#"].get().strip()
                location = entries["Location"].get().strip()
                dc_no = entries["D.C#"].get().strip()
                item = entries["Item"].get().strip()
                quantity = entries["Quantity"].get().strip()
                weight = entries["Weight"].get().strip()
                rate = entries["Rate"].get().strip()
                
                data = {
                    "date": date_str,
                    "truck_no": truck_no,
                    "location": location,
                    "dc_no": dc_no,
                    "item": item,
                    "quantity": quantity,
                    "weight": weight,
                    "rate": rate,
                }
                
                valid, msg = utils.validate_all_fields(data)
                if not valid:
                    utils.show_error(msg)
                    return
                
                freight, tax, total = database.calculate_item_values(
                    int(quantity), float(weight), float(rate), self.tax_rate
                )
                
                self.records[index] = {
                    "serial_no": values[0],
                    "date": date_str,
                    "truck_no": truck_no,
                    "location": location,
                    "dc_no": dc_no,
                    "item_name": item,
                    "quantity": int(quantity),
                    "weight": float(weight),
                    "rate": float(rate),
                    "freight": freight,
                    "srb_tax": tax,
                    "total": total,
                }
                
                self.table.item(selected[0], values=(
                    values[0], date_str, truck_no, location, dc_no, item,
                    quantity, weight, rate, freight, tax, total
                ))
                
                self.update_totals()
                utils.show_info("Record updated successfully!")
                edit_window.destroy()
                
            except Exception as e:
                utils.show_error(f"Failed to update record: {e}")
        
        def cancel_edit():
            edit_window.destroy()
        
        btn_frame = tk.Frame(edit_window, bg="#FFFFFF")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Changes", bg="#5CB85C", fg="white", 
                  font=("Arial", 10, "bold"), width=15, command=save_changes).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Cancel", bg="#D9534F", fg="white", 
                  font=("Arial", 10, "bold"), width=15, command=cancel_edit).pack(side="left", padx=10)

    def prefill_fields(self):
        """Prefill fields with current date or selected month/year"""
        today = datetime.now()
        self.entries["day"].set(str(today.day))
        # ✅ Use the selected month (numeric 1-12)
        self.entries["month"].set(str(self.selected_month))
        self.entries["year"].set(str(self.selected_year))

        if self.truck_number:
            self.entries["truck#"].insert(0, self.truck_number)
            self.entries["truck#"].config(state="disabled")

        if self.rate:
            self.entries["rate"].insert(0, str(self.rate))

    def add_record(self):
        try:
            date_str = f"{self.entries['day'].get()}/{self.entries['month'].get()}/{self.entries['year'].get()}"
            data = {
                "date": date_str,
                "truck_no": self.entries["truck#"].get(),
                "location": "Karachi",
                "dc_no": self.entries["d.c#"].get(),
                "item": self.entries["item"].get(),
                "quantity": self.entries["qty"].get(),
                "weight": self.entries["weight"].get(),
                "rate": self.entries["rate"].get(),
            }

            valid, msg = utils.validate_all_fields(data)
            if not valid:
                utils.show_error(msg)
                return

            if utils.is_duplicate_entry(self.records, data):
                if not utils.ask_confirm("Duplicate entry detected. Do you want to add anyway?"):
                    return

            freight, tax, total = database.calculate_item_values(
                int(data["quantity"]), float(data["weight"]), float(data["rate"]), self.tax_rate
            )

            sno = len(self.records) + 1
            new_row = {
                "serial_no": sno,
                "date": data["date"],
                "truck_no": data["truck_no"],
                "location": data["location"],
                "dc_no": data["dc_no"],
                "item_name": data["item"],
                "quantity": int(data["quantity"]),
                "weight": float(data["weight"]),
                "rate": float(data["rate"]),
                "freight": freight,
                "srb_tax": tax,
                "total": total,
            }

            self.table.insert("", "end", values=(
                sno, data["date"], data["truck_no"], data["location"],
                data["dc_no"], data["item"], data["quantity"],
                data["weight"], data["rate"], freight, tax, total
            ))

            self.records.append(new_row)
            self.update_totals()
            utils.clear_entry_fields(self.entries)
            self.prefill_fields()

        except Exception as e:
            utils.show_error(f"Failed to add record: {e}")

    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            utils.show_warning("Please select a row to delete.")
            return
        if not utils.ask_confirm("Are you sure you want to delete this record?"):
            return
        for sel in selected:
            index = self.table.index(sel)
            self.table.delete(sel)
            self.records.pop(index)
        self.update_totals()

    def clear_all(self):
        if not utils.ask_confirm("Are you sure you want to clear all records?"):
            return
        for item in self.table.get_children():
            self.table.delete(item)
        self.records.clear()
        self.update_totals()

    def update_totals(self):
        total_f = sum(r["freight"] for r in self.records)
        total_t = sum(r["srb_tax"] for r in self.records)
        total_a = sum(r["total"] for r in self.records)
        self.total_freight.set(round(total_f, 2))
        self.total_tax.set(round(total_t, 2))
        self.total_amount.set(round(total_a, 2))

    def save_bill(self):
        if not self.records:
            utils.show_error("Cannot save empty bill. Please add at least one record.")
            return
        bill_date_iso = database.parse_ddmmyyyy_to_iso(self.records[0]["date"])
        bill_data = {
            "bill_date": bill_date_iso,
            "company_name": self.company_name,
            "total_freight": self.total_freight.get(),
            "total_tax": self.total_tax.get(),
            "total_amount": self.total_amount.get(),
        }
        items = []
        for r in self.records:
            items.append({
                "serial_no": r["serial_no"],
                "entry_date": database.parse_ddmmyyyy_to_iso(r["date"]),
                "truck_no": r["truck_no"],
                "dc_no": r["dc_no"],
                "location": r["location"],
                "item_name": r["item_name"],
                "quantity": r["quantity"],
                "weight": r["weight"],
                "rate": r["rate"],
                "freight": r["freight"],
                "srb_tax": r["srb_tax"],
                "total": r["total"],
            })
        try:
            bill_id = database.save_bill(self.conn, bill_data, items)
            utils.show_info(f"Bill #{bill_id} saved successfully!")
        except Exception as e:
            utils.show_error(f"Database Error: {e}")

    def export_excel(self):
        """Export current bill to Excel - uses stored month/year"""
        if not self.records:
            utils.show_error("No data to export.")
            return
        
        # ✅ Calculate bill period from selected month/year
        months = ["January", "February", "March", "April", "May", "June",
                 "July", "August", "September", "October", "November", "December"]
        month_name = months[self.selected_month - 1]
        
        # Get first and last day of selected month
        from calendar import monthrange
        last_day = monthrange(int(self.selected_year), self.selected_month)[1]
        
        bill_from = f"01/{self.selected_month:02d}/{self.selected_year}"
        bill_to = f"{last_day}/{self.selected_month:02d}/{self.selected_year}"
        
        bill_header = {
            "bill_id": "N/A",
            "company_name": self.company_name,
            "bill_from": bill_from,
            "bill_to": bill_to,
            "total_freight": self.total_freight.get(),
            "total_tax": self.total_tax.get(),
            "total_amount": self.total_amount.get(),
        }
        
        # ✅ Pass selected_month and selected_year to Excel export
        export_bill_to_excel(
            bill_header, 
            self.records, 
            logo_path="logo.png",
            selected_month=self.selected_month,
            selected_year=int(self.selected_year)
        )

    def delete_bill(self):
        try:
            bills = database.search_bills(self.conn, limit=100)
            if not bills:
                utils.show_info("No saved bills found in the database.")
                return

            delete_window = tk.Toplevel(self.root)
            delete_window.title("Delete Saved Bill")
            delete_window.geometry("600x300")
            delete_window.resizable(False, False)

            tk.Label(delete_window, text="Select a bill to delete:", font=("Arial", 11, "bold")).pack(pady=5)

            columns = ("Bill ID", "Bill Date", "Company", "Total Amount")
            tree = ttk.Treeview(delete_window, columns=columns, show="headings", height=10)
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, anchor="center", width=130)
            tree.pack(fill="both", expand=True, padx=10, pady=5)

            for bill in bills:
                tree.insert("", "end", values=(
                    bill["bill_id"],
                    bill["bill_date"],
                    bill["company_name"],
                    round(bill["total_amount"], 2),
                ))

            def confirm_delete():
                selected = tree.selection()
                if not selected:
                    utils.show_warning("Please select a bill to delete.")
                    return
                item = tree.item(selected[0])
                bill_id = item["values"][0]

                if utils.ask_confirm(f"Are you sure you want to delete Bill #{bill_id}?"):
                    database.delete_bill(self.conn, bill_id)
                    utils.show_info(f"Bill #{bill_id} deleted successfully!")
                    delete_window.destroy()

            tk.Button(delete_window, text="Delete Selected Bill", bg="#E74C3C", fg="white",
                      font=("Arial", 10, "bold"), command=confirm_delete).pack(pady=10)

        except Exception as e:
            utils.show_error(f"Failed to delete bill: {e}")

    def load_bill(self):
        try:
            bills = database.search_bills(self.conn, limit=100)
            if not bills:
                utils.show_info("No saved bills found in the database.")
                return

            load_window = tk.Toplevel(self.root)
            load_window.title("Manage Saved Bills")
            load_window.geometry("800x400")
            load_window.resizable(True, True)

            tk.Label(load_window, text="Select a bill to load or delete:", font=("Arial", 11, "bold")).pack(pady=5)

            columns = ("Bill ID", "Bill Date", "Company", "Total Amount")
            tree = ttk.Treeview(load_window, columns=columns, show="headings", height=12)
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, anchor="center", width=160)
            tree.pack(fill="both", expand=True, padx=10, pady=5)

            for bill in bills:
                tree.insert("", "end", values=(
                    bill["bill_id"],
                    bill["bill_date"],
                    bill["company_name"],
                    round(bill["total_amount"], 2),
                ))

            def select_bill():
                selected = tree.selection()
                if not selected:
                    utils.show_warning("Please select a bill to load.")
                    return
                item = tree.item(selected[0])
                bill_id = item["values"][0]
                self.load_bill_data(bill_id)
                load_window.destroy()

            def delete_bill():
                selected = tree.selection()
                if not selected:
                    utils.show_warning("Please select a bill to delete.")
                    return
                item = tree.item(selected[0])
                bill_id = item["values"][0]
                if utils.ask_confirm(f"Are you sure you want to delete Bill #{bill_id}?"):
                    database.delete_bill(self.conn, bill_id)
                    utils.show_info(f"Bill #{bill_id} deleted successfully!")
                    tree.delete(selected[0])

            btn_frame = tk.Frame(load_window, bg="#E8E8E8")
            btn_frame.pack(fill="x", pady=10)

            tk.Button(btn_frame, text="Load Selected Bill", bg="#5CB85C", fg="white",
                      font=("Arial", 10, "bold"), width=18, command=select_bill).pack(side="left", padx=20)

            tk.Button(btn_frame, text="Delete Selected Bill", bg="#E74C3C", fg="white",
                      font=("Arial", 10, "bold"), width=18, command=delete_bill).pack(side="right", padx=20)

        except Exception as e:
            utils.show_error(f"Failed to load or delete bills: {e}")

    def load_bill_data(self, bill_id: int):
        try:
            result = database.get_bill(self.conn, bill_id)
            if not result:
                utils.show_error("Bill not found.")
                return

            bill = result["bill"]
            items = result["items"]

            for item in self.table.get_children():
                self.table.delete(item)
            self.records.clear()

            for i, r in enumerate(items, start=1):
                entry_date = r["entry_date"]
                if not isinstance(entry_date, str):
                    entry_date = entry_date.strftime("%Y-%m-%d")
                formatted_date = datetime.strptime(entry_date, "%Y-%m-%d").strftime("%d/%m/%Y")

                self.table.insert("", "end", values=(
                    i, formatted_date,
                    r["truck_no"], r["location"], r["dc_no"], r["item_name"],
                    r["quantity"], r["weight"], r["rate"], r["freight"], r["srb_tax"], r["total"]
                ))
                self.records.append({
                    "serial_no": i,
                    "date": formatted_date,
                    "truck_no": r["truck_no"],
                    "location": r["location"],
                    "dc_no": r["dc_no"],
                    "item_name": r["item_name"],
                    "quantity": r["quantity"],
                    "weight": r["weight"],
                    "rate": r["rate"],
                    "freight": r["freight"],
                    "srb_tax": r["srb_tax"],
                    "total": r["total"],
                })

            self.update_totals()
            utils.show_info(f"Bill #{bill_id} loaded successfully!")

        except Exception as e:
            utils.show_error(f"Error loading bill data: {e}")

