import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog
from tkinter import *
import pandas as pd
import numpy as np
import customtkinter

'''
Function used to conduct the cleaning of the tables operation, removing rows and columns.
Firstly takes in a file from the user, detects if it is a CSV or XLSX, does the approrpirate pandas operation to turn it into a dataframe
then generates a table in the GUI using the values present in the table and offers the user to delete rows and columns from the table or even transpose the axes. The axes transpose can be a little finicky since the UI is not meant for incredibly wide tables
'''
def clean_tables():
    global rows_ent, cols_ent, df, rows, cols, entries, rows_del, cols_ent, info, confirm_changes, cols_del, filename, exten, switch_axes
    filename = filedialog.askopenfilename(title="Select a file to upload", filetypes= [("Excel file", "*.xlsx"), ("csv file", "*.csv")])
    home_screen_deac()
    exten_index = filename.find(".")
    exten= filename[exten_index:]

    try:
        if exten == ".xlsx":
            df = pd.read_excel(filename)
        else:
            df = pd.read_csv(filename)
    except Exception as E:
        messagebox.showerror("Unsupported File Type", "File Type entered is not supported, use a CSV or XLSX")
        return

    rows = len(df)
    cols = len(df.columns)

    entries = []
    for i in range(rows):
        row_entries = []
        for j in range(cols):
            value = df.iloc[i,j]
            e = Entry(window, width=10, state='normal')
            if value is np.nan:
                value =''
            e.insert(0, value)
            e.config(state='disabled')
            e.grid(row=i, column =j)
            row_entries.append(e)
        entries.append(row_entries)

    info = tk.Label(window, text="For the deletion, ensure the number entered is relative\n to the current state of the table not the original table. For each starting at 1 ")
    info.grid(row=0, column=30)

    rows_ent = tk.Entry(window)
    rows_ent.grid(row=1, column=30)
    rows_del = tk.Button(window, text="Delete row entered above", command=row_del)
    rows_del.grid(row=3, column=30)


    cols_ent = tk.Entry(window)
    cols_ent.grid(row=1, column=34)
    cols_del = tk.Button(window, text="Delete column entered above", command=col_del)
    cols_del.grid(row=3, column=34)

    switch_axes = tk.Button(window, text="Swap rows and columns", command=switch_ax)
    switch_axes.grid(row=4, column=30)

    confirm_changes = tk.Button(window, text="Confirm changes to table", command=confirm_chg)
    confirm_changes.grid(row=5, column=30)

#transpose axes function, updates the table entries in the UI accordingly and changes the row and column values to the new values.
def switch_ax():
    global df, rows, cols

    df = df.transpose()
    for r in range(len(entries)):
        for c in range(len(entries[0])):
            entries[r][c].grid_forget()
    entries.clear()
    rows  = len(df)
    cols = len(df.columns)
    dimensions_deac()
    for i in range(rows):
        row_entries = []
        for j in range(cols):
            value = df.iloc[i,j]
            e = Entry(window, width=10, state='normal')
            if value is np.nan:
                value =''
            e.insert(0, value)
            e.config(state='disabled')
            e.grid(row=i, column =j)
            row_entries.append(e)
        entries.append(row_entries)
    info.grid(row=0, column=30)
    rows_ent.grid(row=1, column=30)
    rows_del.grid(row=3, column=30)
    cols_ent.grid(row=1, column=34)
    cols_del.grid(row=3, column=34)
    switch_axes.grid(row=4, column=30)
    confirm_changes.grid(row=5, column=30)


#helper function to deactivate the UI elements related to dimensions modification
def dimensions_deac():
    rows_ent.grid_forget()
    rows_del.grid_forget()
    cols_ent.grid_forget()
    cols_del.grid_forget()
    info.grid_forget()
    confirm_changes.grid_forget()
    switch_axes.grid_forget()

#intermediate helper function, deactivates the dimensions elements and then prompts the user to enter the author and date for the source of the table. then allows the user to save the table as a CSV or XLSX
def confirm_chg():
    global author_lab, author_ent, date_lab, date_ent, save_table, csv_radio, xlsx_radio, extension

    dimensions_deac()

    author_lab = tk.Label(window, text="Enter the author of the article/table")
    author_lab.grid(row=0, column=30)
    author_ent = tk.Entry(window)
    author_ent.grid(row=1, column=30)

    date_lab = tk.Label(window, text="Enter the date of the article/table")
    date_lab.grid(row=0, column=34)
    date_ent = tk.Entry(window)
    date_ent.grid(row=1, column=34)

    extension = tk.IntVar(window, -1)
    csv_radio = tk.Radiobutton(window, text="Save as CSV", variable=extension, value=1)
    csv_radio.grid(row=4, column=30)
    xlsx_radio = tk.Radiobutton(window, text="Save as XLSX", variable=extension, value=2)
    xlsx_radio.grid(row=4, column=34)

    save_table = tk.Button(window, text="Save Current Table", command=save)
    save_table.grid(row=5, column=30)

'''
save function that first inserts two new columns at the front of the table new index 0 being Author and index 1 containing Date
then saves the table as the specified file type, cleans up variables on the backend to be prepared for new tables and returns the user to the main screen
'''
def save():
    auth = ""
    date = ""
    try:
        auth = str(author_ent.get())
        date = str(date_ent.get())
    except Exception:
        messagebox.showerror("Empty Field", "Author and Date field cannot be empty")

    new_file = ""
    final_data = []
    for row in range(len(entries)):
        temp_array = []
        for col in range(len(entries[0])):
            temp_array.append(entries[row][col].get())
        final_data.append(temp_array)

    mod_data = [''] * rows
    mod_data[0] = date
    df.insert(0, 'Date', mod_data)
    mod_data[0] = auth

    df.insert(0, 'Author', mod_data)

    if extension.get() ==-1:
        messagebox.showerror("No File Type", "No output file type selected")
        return
    elif extension.get() == 1:
        if exten == "xlsx":
            new_file = filename[:-6] + "-modified.csv"
        else:
            new_file = filename[:-5] +"-modified.csv"
        df.to_csv(new_file, index=False)
    else:
        if exten == "xlsx":
            new_file = filename[:-6] + "-modified.xlsx"
        else:
            new_file = filename[:-5] +"-modified.xlsx"
        df.to_excel(new_file, index=False)
    author_lab.grid_forget()
    author_ent.grid_forget()
    author_ent.delete(0, tk.END)
    date_lab.grid_forget()
    date_ent.grid_forget()
    date_ent.delete(0, tk.END)
    save_table.grid_forget()
    csv_radio.grid_forget()
    xlsx_radio.grid_forget()
    messagebox.showinfo("Table Exported", f"Table successfully exported as {new_file}")
    for r in range(len(entries)):
        for c in range(len(entries[0])):
            entries[r][c].grid_forget()
    entries.clear()
    table_cleaner.grid(row=1, column=0, ipady=10)
    table_merger.grid(row=3, column=0, ipady=10)

#conducts the row deletion of the dataframe, drops the selected row then resets the UI table to correspond to the updated dataframe
def row_del():
    global df, rows
    row = -1
    try:
        while int(rows_ent.get()) <=0:
            messagebox.showwarning("Invalid Row", "Row entered must be positive")
            return
    except Exception:
        messagebox.showwarning("Invalid Row", "Field cannot take characters")
        return
    row = int(rows_ent.get())
    rows_ent.delete(0, tk.END)
    if row > rows:
        messagebox.showerror("Invalid Row", "Row entered exceeds the amount of rows in the table")
        return
    elif rows == 0:
        messagebox.showerror("No Rows", "No rows present in table")
        return
    df = df.drop(row-1)
    df = df.reset_index(drop=True)

    for r in range(len(entries)):
        for c in range(len(entries[0])):
            entries[r][c].grid_forget()
    entries.clear()
    rows -= 1
    for i in range(rows):
        row_entries = []
        for j in range(cols):
            value = df.iloc[i,j]
            e = Entry(window, width=10, state='normal')
            if value is np.nan:
                value =''
            e.insert(0, value)
            e.config(state='disabled')
            e.grid(row=i, column =j)
            row_entries.append(e)
        entries.append(row_entries)

#conducts the column deletion of the dataframe, drops the selected column then resets the UI table to correspond to the updated dataframe
def col_del():
    global df, cols
    col = -1
    try:
        while int(cols_ent.get()) <= 0:
            messagebox.showwarning("Invalid Column", "Column entered must be positive")
            return
    except Exception:
        messagebox.showwarning("Invalid Column", "Field cannot take characters")
        return
    col = int(cols_ent.get())
    cols_ent.delete(0, tk.END)
    if col > cols:
        messagebox.showerror("Invalid Column", "Column entered exceeds the amount of columns in the table")
        return
    elif cols == 0:
        messagebox.showerror("No Columns", "No columns present in table")
        return

    df = df.drop(df.columns[col-1], axis=1)
    df = df.reset_index(drop=True)

    for r in range(len(entries)):
        for c in range(len(entries[0])):
            entries[r][c].grid_forget()
    entries.clear()
    cols -= 1
    for i in range(rows):
        row_entries = []
        for j in range(cols):
            value = df.iloc[i, j]
            e = Entry(window, width=10, state='normal')
            if value is np.nan:
                value = ''
            e.insert(0, value)
            e.config(state='disabled')
            e.grid(row=i, column=j)
            row_entries.append(e)
        entries.append(row_entries)

#intermediate function, just deactivates the home screen and begins the merge
def merge_tables():
    home_screen_deac()
    merge_start()

#deactivates the home screen
def home_screen_deac():
    table_cleaner.grid_forget()
    table_merger.grid_forget()
'''
starts the actual merge UI sequence. Gets a file from the user, detects the file extension and does the appropriate pandas function, then displays the initial table on the UI
Prompts the user for any additional tables as well as the capability to save as CSV or XLSX and the save button
'''
def merge_start():
    global df_merge, entries_merge, extension_merge, csv_radio, xlsx_radio, merge_button, save_table
    filename = filedialog.askopenfilename(title="Select a file to upload", filetypes= [("Excel file", "*.xlsx"), ("csv file", "*.csv")])
    exten_index = filename.find(".")
    exten = filename[exten_index:]

    try:
        if exten == ".xlsx":
            df_merge = pd.read_excel(filename)
        else:
            df_merge = pd.read_csv(filename)
    except Exception as E:
        messagebox.showerror("Unsupported File Type", "File Type entered is not supported, use a CSV or XLSX")
        return

    rows = len(df_merge)
    cols = len(df_merge.columns)

    entries_merge = []
    for i in range(rows):
        row_entries = []
        for j in range(cols):
            value = df_merge.iloc[i, j]
            e = Entry(window, width=10, state='normal')
            if value is np.nan:
                value = ''
            e.insert(0, value)
            e.config(state='disabled')
            e.grid(row=i, column=j)
            row_entries.append(e)
        entries_merge.append(row_entries)
    merge_button = tk.Button(window, text="Select Additional files for merging", command=merge)
    merge_button.grid(row=0, column =30)

    extension_merge = tk.IntVar(window, -1)
    csv_radio = tk.Radiobutton(window, text="Save as CSV", variable=extension_merge, value=1)
    csv_radio.grid(row=1, column=30)
    xlsx_radio = tk.Radiobutton(window, text="Save as XLSX", variable=extension_merge, value=2)
    xlsx_radio.grid(row=2, column=30)

    save_table = tk.Button(window, text="Save Current Table", command=save_merge)
    save_table.grid(row=3, column=30)

#function that prompts a dialog sequence to get a file name to save the merged file as, then saves the file using the file format selected and resets the UI and brings the user back to the main screen
def save_merge():
    dialog = customtkinter.CTkInputDialog(text="Enter a file name to save to, exclude the extension", title="File Name Input")
    final_filename = dialog.get_input()
    try:
        if extension_merge.get() == -1:
            messagebox.showerror("No File Type", "No output file type selected")
            return
        elif extension_merge.get() == 1:
            new_file = final_filename +".csv"
            df_merge.to_csv(new_file, index=False)
        else:
            new_file = final_filename + ".xlsx"
            df_merge.to_excel(new_file, index=False)
    except Exception:
        messagebox.showerror("Save Error", "Error saving file, try a different file name")

    messagebox.showinfo("Table Exported", f"Table successfully exported as {new_file}")
    for r in range(len(entries_merge)):
        for c in range(len(entries_merge[0])):
            entries_merge[r][c].grid_forget()
    entries_merge.clear()
    merge_deac()
    table_cleaner.grid(row=1, column=0, ipady=10)
    table_merger.grid(row=3, column=0, ipady=10)

'''
actual table merge function, will read the new file and make a dataframe for it and then concatenate it to the existing dataframe
following this it will reset the table UI and update it in accordance to the updated dataframe
'''
def merge():
    global df_merge, entries_merge, exten, filename_merge
    filename_merge = filedialog.askopenfilename(title="Select a file to upload", filetypes=[("Excel file", "*.xlsx"), ("csv file", "*.csv")])
    exten_index = filename_merge.find(".")
    exten = filename_merge[exten_index:]

    for r in range(len(entries_merge)):
        for c in range(len(entries_merge[0])):
            entries_merge[r][c].grid_forget()
    entries_merge.clear()

    try:
        if exten == ".xlsx":
            df2 = pd.read_excel(filename_merge)
        else:
            df2 = pd.read_csv(filename_merge)
    except Exception as E:
        messagebox.showerror("Unsupported File Type", "File Type entered is not supported, use a CSV or XLSX")
        return
    df_merge = pd.concat([df_merge, df2])

    rows = len(df_merge)
    cols = len(df_merge.columns)

    entries_merge = []
    for i in range(rows):
        row_entries = []
        for j in range(cols):
            value = df_merge.iloc[i, j]
            e = Entry(window, width=10, state='normal')
            if value is np.nan:
                value = ''
            e.insert(0, value)
            e.config(state='disabled')
            e.grid(row=i, column=j)
            row_entries.append(e)
        entries_merge.append(row_entries)

#deactivates the elements related to merging tables
def merge_deac():
    csv_radio.grid_forget()
    xlsx_radio.grid_forget()
    merge_button.grid_forget()
    save_table.grid_forget()

if __name__ == "__main__":
    window = tk.Tk()
    window.title("Table Merger")
    window.geometry("1920x1080")

    table_cleaner = tk.Button(window, text="Clean Tables", command=clean_tables)
    table_cleaner.grid(row=1, column=0, ipady=10)
    table_merger = tk.Button(window, text="Merge Tables", command=merge_tables)
    table_merger.grid(row=3, column=0, ipady=10)

    window.mainloop()