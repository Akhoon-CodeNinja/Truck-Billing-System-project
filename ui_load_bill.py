# ui_load_bill.py - WITH DATE SEARCH FEATURE
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import ui_main
import database
import utils

def view_existing_bill(parent):
    """
    Opens a window to select, load, or delete an existing bill.
    NOW WITH DATE SEARCH!
    """
    try:
        conn = database.get_connection()
        bills = database.search_bills(conn, limit=1000)
        if not bills:
            utils.show_info("No saved bills found.")
            return

        parent.withdraw()  # Hide dashboard while loading bills

        # Selection window
        load_window = tk.Toplevel(parent)
        load_window.title("View Existing Bills")
        load_window.geometry("900x600")
        load_window.resizable(True, True)
        load_window.configure(bg="#FFFFFF")

        # ✅ HEADER
        tk.Label(load_window, text="📋 View Existing Bills", 
                font=("Arial", 16, "bold"), bg="#FFFFFF", fg="#4472C4").pack(pady=10)

        # ✅ DATE SEARCH FRAME
        search_frame = tk.Frame(load_window, bg="#E8F4F8", padx=15, pady=10)
        search_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(search_frame, text="🔍 Search by Date:", 
                font=("Arial", 11, "bold"), bg="#E8F4F8").grid(row=0, column=0, sticky="w", padx=5)

        # From Date
        tk.Label(search_frame, text="From:", font=("Arial", 10), bg="#E8F4F8").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        from_date_var = tk.StringVar()
        from_date_entry = tk.Entry(search_frame, textvariable=from_date_var, font=("Arial", 10), width=12)
        from_date_entry.grid(row=1, column=1, padx=5, pady=5)
        from_date_entry.insert(0, "DD/MM/YYYY")
        from_date_entry.config(fg="gray")

        def on_from_focus_in(e):
            if from_date_entry.get() == "DD/MM/YYYY":
                from_date_entry.delete(0, tk.END)
                from_date_entry.config(fg="black")

        def on_from_focus_out(e):
            if from_date_entry.get() == "":
                from_date_entry.insert(0, "DD/MM/YYYY")
                from_date_entry.config(fg="gray")

        from_date_entry.bind("<FocusIn>", on_from_focus_in)
        from_date_entry.bind("<FocusOut>", on_from_focus_out)

        # To Date
        tk.Label(search_frame, text="To:", font=("Arial", 10), bg="#E8F4F8").grid(row=1, column=2, sticky="e", padx=5, pady=5)
        to_date_var = tk.StringVar()
        to_date_entry = tk.Entry(search_frame, textvariable=to_date_var, font=("Arial", 10), width=12)
        to_date_entry.grid(row=1, column=3, padx=5, pady=5)
        to_date_entry.insert(0, "DD/MM/YYYY")
        to_date_entry.config(fg="gray")

        def on_to_focus_in(e):
            if to_date_entry.get() == "DD/MM/YYYY":
                to_date_entry.delete(0, tk.END)
                to_date_entry.config(fg="black")

        def on_to_focus_out(e):
            if to_date_entry.get() == "":
                to_date_entry.insert(0, "DD/MM/YYYY")
                to_date_entry.config(fg="gray")

        to_date_entry.bind("<FocusIn>", on_to_focus_in)
        to_date_entry.bind("<FocusOut>", on_to_focus_out)

        # Search result label
        search_result_label = tk.Label(search_frame, text="", font=("Arial", 9), bg="#E8F4F8", fg="#27AE60")
        search_result_label.grid(row=1, column=6, padx=10)

        # ✅ TABLE FOR BILLS
        table_frame = tk.Frame(load_window, bg="#FFFFFF")
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("Bill ID", "Bill Date", "Company", "Total Amount")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=200)
        tree.pack(side="left", fill="both", expand=True)

        # Scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        vsb.pack(side="right", fill="y")
        tree.configure(yscrollcommand=vsb.set)

        # Store all bills for filtering
        all_bills = bills.copy()

        def populate_table(bill_list):
            """Populate table with given bill list"""
            tree.delete(*tree.get_children())
            for bill in bill_list:
                tree.insert("", "end", values=(
                    bill["bill_id"],
                    bill["bill_date"],
                    bill["company_name"],
                    round(bill["total_amount"], 2),
                ))

        # Initial population
        populate_table(all_bills)

        # ✅ SEARCH FUNCTION
        def search_by_date():
            """Filter bills by date range"""
            from_date_str = from_date_var.get().strip()
            to_date_str = to_date_var.get().strip()

            # Convert DD/MM/YYYY to YYYY-MM-DD for comparison
            from_date_iso = None
            to_date_iso = None

            try:
                if from_date_str and from_date_str != "DD/MM/YYYY":
                    from_date_iso = datetime.strptime(from_date_str, "%d/%m/%Y").strftime("%Y-%m-%d")
                
                if to_date_str and to_date_str != "DD/MM/YYYY":
                    to_date_iso = datetime.strptime(to_date_str, "%d/%m/%Y").strftime("%Y-%m-%d")
            except ValueError:
                utils.show_error("Invalid date format. Please use DD/MM/YYYY")
                return

            # Filter bills
            filtered_bills = []
            for bill in all_bills:
                bill_date = bill["bill_date"]
                
                # Check if date falls within range
                if from_date_iso and bill_date < from_date_iso:
                    continue
                if to_date_iso and bill_date > to_date_iso:
                    continue
                
                filtered_bills.append(bill)

            # Update table
            populate_table(filtered_bills)

            # Update result label
            if filtered_bills:
                search_result_label.config(
                    text=f"✓ Found {len(filtered_bills)} bill(s)",
                    fg="#27AE60"
                )
            else:
                search_result_label.config(
                    text="✗ No bills found",
                    fg="#E74C3C"
                )

        def clear_search():
            """Clear search and show all bills"""
            from_date_var.set("")
            to_date_var.set("")
            from_date_entry.delete(0, tk.END)
            from_date_entry.insert(0, "DD/MM/YYYY")
            from_date_entry.config(fg="gray")
            to_date_entry.delete(0, tk.END)
            to_date_entry.insert(0, "DD/MM/YYYY")
            to_date_entry.config(fg="gray")
            populate_table(all_bills)
            search_result_label.config(text="")

        # Search buttons
        tk.Button(search_frame, text="🔍 Search", bg="#3498DB", fg="white", 
                 font=("Arial", 9, "bold"), width=10, command=search_by_date).grid(row=1, column=4, padx=5)
        
        tk.Button(search_frame, text="Clear", bg="#95A5A6", fg="white", 
                 font=("Arial", 9, "bold"), width=10, command=clear_search).grid(row=1, column=5, padx=5)

        # ✅ ACTION FUNCTIONS
        def select_bill():
            selected = tree.selection()
            if not selected:
                utils.show_warning("Please select a bill to load.")
                return

            item = tree.item(selected[0])
            bill_id = item["values"][0]

            # Fetch full bill data
            bill_data = database.get_bill_details(conn, bill_id)
            if not bill_data:
                utils.show_error("Bill details not found in the database.")
                return

            # Extract values safely
            selected_month = bill_data.get("month", "January")
            selected_year = bill_data.get("year", "2025")
            truck_number = bill_data.get("truck_number", "Unknown")
            rate = bill_data.get("rate", 0.0)

            load_window.destroy()
            parent.destroy()  # Close dashboard

            # Launch main TBMS window with bill details
            root_main = tk.Tk()
            app = ui_main.TBMSApp(
                root_main,
                selected_month=selected_month,
                selected_year=selected_year,
                truck_number=truck_number,
                rate=rate
            )
            app.load_bill_data(bill_id)
            root_main.mainloop()

        def delete_bill():
            """Deletes the selected bill after confirmation."""
            selected = tree.selection()
            if not selected:
                utils.show_warning("Please select a bill to delete.")
                return

            item = tree.item(selected[0])
            bill_id = item["values"][0]

            confirm = messagebox.askyesno(
                "Confirm Delete",
                f"Are you sure you want to delete Bill ID {bill_id}?"
            )

            if confirm:
                try:
                    database.delete_bill(conn, bill_id)
                    tree.delete(selected[0])  # Remove from Treeview
                    
                    # Also remove from all_bills list
                    global all_bills
                    all_bills = [b for b in all_bills if b["bill_id"] != bill_id]
                    
                    utils.show_info(f"Bill ID {bill_id} deleted successfully.")
                except Exception as e:
                    utils.show_error(f"Failed to delete bill: {e}")

        def go_back():
            load_window.destroy()
            parent.deiconify()  # Show dashboard again

        # ✅ BUTTONS
        button_frame = tk.Frame(load_window, bg="#FFFFFF")
        button_frame.pack(pady=15)

        tk.Button(button_frame, text="📂 Load Selected Bill", bg="#27AE60", fg="white",
                  font=("Arial", 10, "bold"), width=20, command=select_bill).grid(row=0, column=0, padx=10)

        tk.Button(button_frame, text="🗑️ Delete Bill", bg="#DC3545", fg="white",
                  font=("Arial", 10, "bold"), width=20, command=delete_bill).grid(row=0, column=1, padx=10)

        tk.Button(button_frame, text="⬅️ Back to Dashboard", bg="#6C757D", fg="white",
                  font=("Arial", 10, "bold"), width=20, command=go_back).grid(row=0, column=2, padx=10)

    except Exception as e:
        utils.show_error(f"Failed to load bills: {e}")