import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog
from tkinter import *
import os
import time
import pandas as pd
import pymupdf
import numpy as np
from PIL import Image, ImageTk
import cv2
import pytesseract

#variable used to keep track of the current row and column in the table presented on the GUI and the scraping function being used
row_emp = None
col_emp = None
string_scrape = True

#part of the button prompt, used to allow the user to select a file from their directory to be processed, it then calls imageCreation to make images of each page
#then makes a 2D matrix that keeps track of data related to page selection. Row 1 keeps track of the page number. Row 2 is the amount of tables on that page. Row 3 is the rotation applied to the page per user request
def selectFile():
    global curPage, scrub_matrix
    curPage = 0
    filename = filedialog.askopenfilename(title="Select a file to upload", filetypes=[("pdf file", "*.pdf*")])
    selectFile.grid_forget()
    imageCreation(filename)
    scrub_matrix = np.empty((3,0))

#creates images of each page present in the file selected by the user using pymupdf. This is saved at the original resolution present in the document
def imageCreation(filename):
    global pages
    doc = pymupdf.open(filename)
    num = doc.page_count
    pages = num
    for page in doc:
        pix = page.get_pixmap(dpi=100)
        pix.save("page-%i.png" % page.number)
    imageSelection(num)

#this function is used to load the current page in the document designated by curPage. It renders the page on the GUI and allows the user to select whether they will scrape the page
#additionally the user can skip to the last page if they have found all the pages they want
def imageSelection( num):
    global curPage, image_label, next_image, var, check_page, rot, img, img_orig, skip_to_last
    rot = 0
    if curPage >= num:
        return
    image_file = "page-" + str(curPage) + ".png"
    img_orig = Image.open(image_file)
    orig_width, orig_height= img_orig.size
    new_width = orig_width //2
    new_height = orig_height //2
    resized = img_orig.resize((new_width,new_height))

    img = ImageTk.PhotoImage(resized)
    image_label = Label(window, image=img)
    image_label.image = img
    image_label.pack()
    var = tk.IntVar()
    next_image = tk.Button(window)
    if curPage == num-1:
        next_image = tk.Button(window, text="Confirm Page Selections", command=confirmSelection)
    else:
        next_image = tk.Button(window, text="Next Image", command=pageConfirm)
    next_image.pack(ipadx=60)

    if curPage < num:
        skip_to_last = tk.Button(window, text='Skip to last page', command=skip)
        skip_to_last.pack()
    check_page = tk.Checkbutton(window, text="Scrub Page", variable=var, onvalue=1, offvalue=0, command=page_scrub)
    check_page.pack()

#function used to skip to the last page in the document, it will check if the user selected the current page to be scraped and will handle the input from the table field as needed and update the scrub_matrix in relation to the page
def skip():
    global curPage, rot, pages, var, scrub_matrix, tables
    if var.get():
        try:
            while int(tables.get()) <= 0:
                messagebox.showwarning("Invalid Tables", "The amount of tables must be greater than 0")
                return -1
        except Exception as e:
            messagebox.showwarning("Invalid Entry", "Field can only take integers")
            return -1
        col_edit = np.where(scrub_matrix[0, :] == curPage)[0]
        scrub_matrix[1, col_edit[0]] = tables.get()
        scrub_matrix[2, col_edit[0]] = rot
        tables.delete(0, tk.END)
        tables.forget()
        table_lab.forget()
        rot = 0
        rotate.forget()
    check_page.forget()
    curPage = pages-1
    image_label.forget()
    next_image.forget()
    skip_to_last.forget()
    imageSelection(pages)

#function called when the user selects the page to be scrubbed. It creates an entry field that the user can enter the tables to scrape off the page. Also present is a rotate 90 degrees button which will rotate the page for the user prior to scraping
#if the user unchecks the check field, it will remove the appropriate entry in the scrub matrix
def page_scrub():
    global curPage, scrub_matrix, tables, rotate, rot, table_lab
    if var.get() ==1:
        new_data = [curPage, 0, 0]
        table_lab = tk.Label(window, text="Enter the amount of tables below")
        table_lab.pack()
        tables = tk.Entry(window)
        tables.pack()
        rotate = tk.Button(window, text="Rotate 90 degrees", command=rotat)
        rotate.pack()
        new_col = np.array(new_data).reshape(3,1)
        scrub_matrix = np.hstack((scrub_matrix, new_col))
    else:
        cols_to_remove = np.where(scrub_matrix[0, :] == curPage)[0]
        scrub_matrix = np.delete(scrub_matrix, cols_to_remove, axis=1)
        tables.delete(0, tk.END)
        tables.forget()
        table_lab.forget()
        rot = 0
        rotate.forget()

#rotates the page in relation to the amount of user input given and updates the image on the screen to show the change
def rotat():
    global image_label, rot, img, img_orig
    rot = (rot + 1) % 4
    rotated_img = img_orig.rotate(-90*rot, expand=True)
    img = ImageTk.PhotoImage(rotated_img)
    image_label.config(image=img)
    image_label.image = img

#handles when the user submits their input for the current page, updates the scrub matrix with the information related to the page that the user gave assuming it is valid and iterates to the next page
def pageConfirm():
    global curPage, pages, var, scrub_matrix, tables, rot
    if var.get()==1:
        try:
            while int(tables.get()) <= 0:
                messagebox.showwarning("Invalid Tables", "The amount of tables must be greater than 0")
                return -1
        except Exception as e:
            messagebox.showwarning("Invalid Entry", "Field cannot take characters")
            return -1
        col_edit = np.where(scrub_matrix[0, :] == curPage)[0]
        scrub_matrix[1, col_edit[0]] = tables.get()
        scrub_matrix[2, col_edit[0]] = rot
        tables.delete(0, tk.END)
        tables.forget()
        table_lab.forget()
        rot = 0
        rotate.forget()
    check_page.forget()
    skip_to_last.forget()
    curPage +=1
    image_label.forget()
    next_image.forget()
    imageSelection(pages)
'''
function that is used on the last page to initiate the cropping sequence
if there was no pages selected to scrape then the program will exit
otherwise it will delete the unused page images from the tmpImages folder
if the page was in the scrub matrix it will apply the appropriate amount of rotation and save over the previous version of the page image
the function then relinquishes control to the cropping sequence
'''
def confirmSelection():
    global pages, scrub_matrix, image_label, next_image, check_page, rotate, tables, rot
    try:
        if scrub_matrix[0][-1] == pages -1:
            scrub_matrix[1, -1] = tables.get()
            scrub_matrix[2, -1] = rot
    except IndexError as E:
        messagebox.showinfo('No Pages', 'No pages selected, exiting in 5 seconds')
        time.sleep(5)
        quit()

    for num in range(0, pages):
        if num not in scrub_matrix[0]:
            try:
                file_path = "page-" + str(num) + ".png"
                os.remove(file_path)
            except Exception as E:
                messagebox.showwarning("Error Cleaning up Files", f"Error occurred in file deletion: {E}")
        else:
            col_search = np.where(scrub_matrix[0, :] == num)[0]
            rot_val = scrub_matrix[2][col_search]
            if  rot_val > 0:
                file_path_rot = "page-" + str(num) + ".png"
                img = Image.open(file_path_rot)
                rotated_img = img.rotate(-90*rot_val, expand=True)
                rotated_img.save(file_path_rot)
    scrub_matrix = np.delete(scrub_matrix, 2, axis=0)
    image_label.forget()
    next_image.forget()
    check_page.forget()
    skip_to_last.forget()
    rotate.forget()
    tables.forget()
    table_lab.forget()
    cropping()

'''
using CV2 the user is prompted to conduct a crop on the pages that they selected
if the user said that a page had several tables the page will appear for the amount of tables that they requested
the crop will crop the page to the area selected by the user and then upscale the image by a factor of 2 to help with scraping
'''
def cropping():
    global page_table, page_table_index
    for page in scrub_matrix[0]:
        page = int(page)
        col_search = np.where(scrub_matrix[0, :] == page)[0]

        table_count = int(scrub_matrix[1][col_search])
        img_path = "page-" + str(page) + ".png"
        for t in range(table_count):
            copy_path = "page-" + str(page) + "-table" + str(t) + ".png"
            img = cv2.imread(img_path)
            x,y,w,h = cv2.selectROI("Select ROI", img, showCrosshair=True, fromCenter=False)
            cropped_image = img[y:y+h, x:x+w]
            cv2.waitKey(0)
            new_width = cropped_image.shape[1] * 2
            new_height = cropped_image.shape[0] * 2
            new_dimensions = (new_width, new_height)
            upscaled = cv2.resize(cropped_image,new_dimensions, interpolation=cv2.INTER_CUBIC)
            cv2.imwrite(copy_path, upscaled)
            cv2.destroyAllWindows()
        try:
            os.remove(img_path)
        except Exception as E:
            messagebox.showwarning("Error Cleaning up Files", f"Error occurred in file deletion: {E}")
    page_table = os.listdir(".")
    page_table_index = 0
    table_config()
'''
function used to take in the dimensions of the table from the user
it will also show the current table being scraped in a popup window for reference for the user
'''
def table_config():
    global row_entry, col_entry, file_path, dimensions, row_label, col_label
    file_path = page_table[page_table_index]
    img = cv2.imread(file_path)
    cv2.imshow('Table', img)

    row_label = tk.Label(window, text="Enter the rows in the table")
    row_entry = tk.Entry(window)
    row_label.grid(row=0, column=30)
    row_entry.grid(row=1, column=30)

    col_label = tk.Label(window, text="Enter the columns in the table")
    col_entry = tk.Entry(window)
    col_label.grid(row=2, column=30)
    col_entry.grid(row=3, column=30)

    dimensions = tk.Button(window, text='Confirm table dimensions', command=table_editing)
    dimensions.grid(row=5, column=30)

#helper function to hide the GUI elements related to taking in table dimensions
def dimensions_format():
    row_entry.grid_forget()
    col_entry.grid_forget()
    dimensions.grid_forget()
    row_label.grid_forget()
    col_label.grid_forget()

'''
called upon submitting table dimensions, will only proceed with valid table dimensions
obtains the scraped data from the table using PyTesseract's image_to_string by default
then generates a pseudo table on the GUI using empty entry fields in accordance to the dimensions entered
The variable that keeps track of all these entry fields is entries, and accessing a certain entry field can be done through entries[row][column] where it will behave as a regular TKinter entry element
also initializes the rest of the GUI in relation to the actual table creation, such as confirm empty cell, current cell in table label, skip cell, export the current table which exports as an XLSX, switch to image_to_data scrape, reset the table, and move to the next table
'''
def table_editing():
    global row_entry, col_entry, file_path, dimensions, entries, empty_label, empty_entry, insert_empty, rows,cols, data_test, current_matrix_val, data_opt_label, data_opt_button, reset_table, export_table_button, next_table, skip_cell_button
    rows = -1
    cols = -1
    try:
        rows = int(row_entry.get())
        cols = int(col_entry.get())
        if rows <= 0 or cols <= 0:
            messagebox.showwarning("Dimensions entered were not valid", "Dimensions entered were not valid, try again")
            row_entry.delete(0, tk.END)
            col_entry.delete(0, tk.END)
            return
    except Exception:
        messagebox.showwarning("Dimensions entered were not valid", "Dimensions entered were not valid, try again")
        row_entry.delete(0, tk.END)
        col_entry.delete(0, tk.END)
        return
    file = file_path
    dimensions_format()
    data = scrape(file)
    data_lines = data.split("\n")
    data_test = remove_items(data_lines, '') #every cell from the table in column major order excluding empty cells

    entries = []
    for i in range(int(rows)):
        row_entries = []
        for j in range(int(cols)):
            e = Entry(window, width=10, state=DISABLED)
            e.grid(row=i, column=j)
            row_entries.append(e)
        entries.append(row_entries)

    empty_label = tk.Label(window, text="Enter the amount of empty cells before the next cell")
    empty_entry = tk.Entry(window)
    empty_label.grid(row=2, column=30)
    empty_entry.grid(row=3, column=30)
    insert_empty = tk.Button(window, text='Confirm empty cells', command=empty_insert)
    insert_empty.grid(row=5, column=30)

    current_matrix_val =tk.Label(window, text ="Current cell in table:")
    current_matrix_val.grid(row=6, column=30)
    current_matrix_val.config(text=f'Current cell in table: {data_test[0]}')

    skip_cell_button = tk.Button(window, text="Skip current cell value", command=skip_cell)
    skip_cell_button.grid(row=8, column=30)


    export_table_button = tk.Button(window, text='Export the current table ', command=export_table)
    export_table_button.grid(row=10, column=30)

    data_opt_label = tk.Label(window, text="This project uses PyTesseract's image_to_string function for scraping by default, \n but if your table isn't rendering properly you can try using image_to_data instead using the button below. \n This takes considerably longer to make a table.")
    data_opt_label.grid(row=2, column=60)

    data_opt_button = tk.Button(window, text="Switch to image_to_data | Will Reset Table", command=data_scrape)
    data_opt_button.grid(row=4, column=60)

    reset_table = tk.Button(window, text="Reset Table", command=table_reset)
    reset_table.grid(row=6, column=60)

    next_table = tk.Button(window, text="Move to next Table", command=next_tab)
    next_table.grid(row=8, column=60)


'''
function used to move the scraping gui to the next table that the user entered to scrape
it will delete all the data contained in the entries 2D array, close the previous table image popup window and reset the table_index variables to handle another table
depending on the currently active scrape method, it will deactivate the GUI elements related to that scrape method
trying to move past the last table will cause the program to exit after 5 seconds
'''
def next_tab():
    global page_table_index, string_scrape, page_table

    for r in range(len(entries)):
        for c in range(len(entries[0])):
            entries[r][c].grid_forget()
    entries.clear()
    cv2.destroyAllWindows()
    empty_insert_data.table_index = 0
    empty_insert.table_index = 0
    if page_table_index < len(page_table) -1:
        page_table_index += 1
        dimensions_format()
        if string_scrape == True:
            table_edit_gui_string()
        else:
            table_edit_gui_data()
        table_config()
    else:
        messagebox.showinfo("No More Tables", "No more tables to scrape :)\n Exiting in 5 seconds")
        time.sleep(5)
        quit()

#deactivates all the gui elements related to image_to_string table creation on the GUI
def table_edit_gui_string():
    empty_label.grid_forget()
    empty_entry.grid_forget()
    insert_empty.grid_forget()
    data_opt_label.grid_forget()
    data_opt_button.grid_forget()
    current_matrix_val.grid_forget()
    reset_table.grid_forget()
    export_table_button.grid_forget()
    current_matrix_val.grid_forget()
    next_table.grid_forget()
    skip_cell_button.grid_forget()

#calls the scrape function to obtain the scraped information using image_to_data and then filters out any instances from the scrap that were not detected to be words and returns it as a list
def data_scrape():
    global data_filtered, string_scrape, current_matrix_val_data
    string_scrape = False
    current_matrix_val_data = tk.Label(window, text="Current cell in table:")
    data = scrape_data(file_path)
    filtered = data[data['word_num'] >0] #returns only valid instances of characters or words
    data_filtered = filtered['text'].tolist()
    table_reset()
    table_edit_gui_string()
    data_scrape_table()

'''
function used to handle the GUI when using image_to_data
contains elements similar to image_to_string: confirm empty cells, current cell, skip current cell, reset table, export table as XLSX, switch to image_to_string, and move to next table
image_to_data also contains merge cell to handle instances of when cell data has been split into several instances, thus allowing the user to merge several scraped data entries into one table entry
image_to_data also traverses column by column instead of row by row like image_to_string
'''
def data_scrape_table():
    global empty_entry_data, current_matrix_val_data, empty_label_data, insert_empty_data, merge_cells_button, skip_cell_button, string_opt_button, next_table

    empty_label_data = tk.Label(window, text="Enter the amount of empty cells before the next cell")
    empty_entry_data = tk.Entry(window)
    empty_label_data.grid(row=2, column=30)
    empty_entry_data.grid(row=3, column=30)
    insert_empty_data = tk.Button(window, text='Confirm empty cells', command=empty_insert_data)
    insert_empty_data.grid(row=5, column=30)

    current_matrix_val_data.grid(row=6, column=30)
    current_matrix_val_data.config(text=f'Current cell in table: {data_filtered[0]}')

    merge_cells_button = tk.Button(window, text='Merge current cell with previous table value', command=merge_cell)
    merge_cells_button.grid(row=8, column=30)

    skip_cell_button = tk.Button(window, text="Skip current cell value", command=skip_cell)
    skip_cell_button.grid(row=10, column=30)

    repeat_cell = tk.Button(window, text="Repeat Last Cell Value", command=repeat_last)
    repeat_cell.grid(row=12, column=30)

    reset_table = tk.Button(window, text="Reset Table", command=table_reset)
    reset_table.grid(row=14, column=30)

    export_table_button = tk.Button(window, text='Export the current table ', command=export_table)
    export_table_button.grid(row=16, column=30)

    string_opt_button = tk.Button(window, text="Switch to image_to_string | Will Reset Table", command=string_scrape_sw)
    string_opt_button.grid(row=4, column=60)

    next_table = tk.Button(window, text="Move to next Table", command=next_tab)
    next_table.grid(row=6, column=60)

#for image_to_data, allows the user to repeat the cell from the previous GUI table cell. useful for when a table column header spans two cells logically but not physically
def repeat_last():
    global col_emp, row_emp, cols, rows
    cur_row = None
    cur_col = None
    if row_emp == 0 and col_emp == 0:  # not valid, first cell needs to be inserted first
        return
    elif col_emp == 0:  # wrapping around to the previous row
        cur_row = row_emp - 1
        cur_col = cols - 1
    else:  # within the same row
        cur_col = (col_emp % cols) - 1
        cur_row = row_emp
    prev_cell = entries[cur_row][cur_col].get()
    entries[row_emp][col_emp].config(state="normal")
    entries[row_emp][col_emp].insert(0, prev_cell)
    entries[row_emp][col_emp].config(state="disabled")
    col_emp = (col_emp + 1) % cols
    if col_emp == 0:
        row_emp += 1

#deactivates the GUI elements related to table creation when using image_to_data
def table_edit_gui_data():
    empty_label_data.grid_forget()
    empty_entry_data.grid_forget()
    insert_empty_data.grid_forget()
    current_matrix_val_data.grid_forget()
    merge_cells_button.grid_forget()
    skip_cell_button.grid_forget()
    reset_table.grid_forget()
    export_table_button.grid_forget()
    string_opt_button.grid_forget()
    next_table.grid_forget()

#switches the scraping method to image_to_string, fundamentally it just resets the scrape variable and the GUI to handle image_to_string
def string_scrape_sw():
    global string_scrape, current_matrix_val
    string_scrape = True
    table_edit_gui_data()
    current_matrix_val = tk.Label(window, text="Current cell in table:")
    table_reset()
    table_editing()

#function used to skip the current entry from the scraped data, will move the index to the next item from the scraped data. also updates the current cell labels in accordance to the function being used
def skip_cell():
    global string_scrape
    if string_scrape == True:
        empty_insert.table_index += 1
        current_matrix_val.config(text=f'Current cell in table: {data_test[empty_insert.table_index]}')
        return
    empty_insert_data.table_index += 1
    current_matrix_val_data.config(text=f'Current cell in table: {data_filtered[empty_insert_data.table_index ]}')

'''
function used to handle the blanks inserted by the user and then update the table data in relation to the input
'''
def empty_insert_data():
    global table_index, row_emp, col_emp

    blanks = 99
    try:
        while int(empty_entry_data.get()) <0:
            if empty_entry_data.get() is None:
                blanks = 0
                break
            elif int(empty_entry_data.get()) < 0:
                messagebox.showwarning('Empty Spaces Error', 'Field must be positive')
                return
        blanks = int(empty_entry_data.get())
    except ValueError as E:
        if empty_entry_data.get() == '':
            blanks = 0
        else:
            messagebox.showwarning('Empty Spaces Error', 'Field can only take positive integers or 0')

    empty_entry_data.delete(0, tk.END)
    if not hasattr(empty_insert_data, 'table_index'):
        empty_insert_data.table_index = 0
    if empty_insert_data.table_index == 0:
        row_emp = 0
        col_emp = 0
        update_table_data(row_emp, col_emp, empty_insert_data.table_index, blanks)
    else:
        col_emp = (col_emp % int(cols)) #using the rows value inputted by the user
        if col_emp ==0:
            row_emp += 1
        update_table_data(row_emp, col_emp, empty_insert_data.table_index, blanks)
    empty_insert_data.table_index +=1


'''
complicated function, for image_to_data, it will insert the amount of blanks entered if any into the table, since image_to_data is column by column it will insert the blanks column by column
in its current state it can handle blanks that fill up the current row and spillover into the next row, any amount of blanks over that will cause procedural errors and make the table not look as intended
after inserting the blanks, if any, it will then insert the next cell from the scraped data into the next cell in the GUI table
'''
def update_table_data(row, column, index, blanks):
    global row_emp , col_emp
    overflow = False
    if blanks > 0:
        for b in range(blanks):
            entries[row][column + b].config(state='normal')
            entries[row][column + b].insert(0,'')
            entries[row][column + b].config(state='disabled')
            if (column + b) == cols -1:
                row += 1
                row_emp +=1
                blanks -= (b+1)
                column = 0
                overflow = True
                break
        if overflow:
            for c in range(blanks):
                entries[row][column + b].config(state='normal')
                entries[row][column + b].insert(0, '')
                entries[row][column + b].config(state='disabled')
        empty_entry_data.delete(0, tk.END)
        value = data_filtered[index]
        entries[row][column + int(blanks)].config(state='normal')
        entries[row][column + int(blanks)].insert(0, value)
        entries[row][column + int(blanks)].config(state='disabled')
        col_emp = (column + int(blanks) +1) % cols
    else:
        value = data_filtered[index]
        entries[row][column].config(state='normal')
        entries[row][column].delete(0, 'end')
        entries[row][column].insert(0, value)
        entries[row][column].config(state='disabled')
        col_emp +=1
    if index < len(data_filtered):
        current_matrix_val_data.config(text=f'Current cell in table: {data_filtered[index + 1]}')
    else:
        current_matrix_val.config(text=f'End of table')

'''
function used for image_to_data, for instances of when the scraped data is fractured such as when "CEM (n = 256)" turns into "CEM" "(n " "= " "256)" 
this function allows the user to merge the previously modified cell with the incoming data from the scraped data variable so it can be reconstructed properly
can wrap around to previous rows, but it is primarily the most useful during the same row
'''
def merge_cell():
    cur_row = None
    cur_col = None
    if row_emp ==0 and col_emp ==0: #not valid, first cell needs to be inserted first
        return
    elif col_emp == 0: #wrapping around to the previous row
        cur_row = row_emp -1
        cur_col = cols -1
    else: #within the same row
        cur_col = (col_emp % cols) -1
        cur_row = row_emp
    cur_val = entries[cur_row][cur_col].get()
    next_val = data_filtered[empty_insert_data.table_index]
    new_val = cur_val + ' ' + next_val
    entries[cur_row][cur_col].config(state='normal')
    entries[cur_row][cur_col].delete(0, tk.END)
    entries[cur_row][cur_col].insert(0, new_val)
    entries[cur_row][cur_col].config(state='disabled')
    empty_insert_data.table_index += 1

    if empty_insert_data.table_index < len(data_filtered):
        current_matrix_val_data.config(text=f'Current cell in table: {data_filtered[empty_insert_data.table_index]}')
    else:
        current_matrix_val.config(text=f'End of table')

#function used to reset the GUI table, also resets the index of the scrape data variable. Updates the current cell label accordingly
def table_reset():
    global entries, table_index, row_emp, col_emp, current_matrix_val_data, current_matrix_val

    for i in range(len(entries)):
        for j in range(len(entries[0])):
            entries[i][j].config(state='normal')
            entries[i][j].delete(0, 'end')
            entries[i][j].config(state='disabled')
    empty_insert.table_index  = 0
    empty_insert_data.table_index = 0
    row_emp = 0
    col_emp = 0

    if string_scrape == True:
        current_matrix_val.config(text=f'Current cell in table: {data_test[0]}')
    else:
        current_matrix_val_data.config(text=f'Current cell in table: {data_filtered[0]}')

#inserts empty cells but for image_to_string. Functions vertically instead of horizontally like image_to_data. Beyond that the function is very similar
def empty_insert():
    global table_index, row_emp, col_emp
    blanks = 99
    try:
        while int(empty_entry.get()) <0:
            if empty_entry.get() is None:
                blanks = 0
                break
            elif int(empty_entry.get()) < 0:
                messagebox.showwarning('Empty Spaces Error', 'Field must be positive')
                return
        blanks = int(empty_entry.get())
    except ValueError as E:
        if empty_entry.get() == '':
            blanks = 0
        else:
            messagebox.showwarning('Empty Spaces Error', 'Field can only take positive integers or 0')

    empty_entry.delete(0, tk.END)
    if not hasattr(empty_insert, 'table_index'):
        empty_insert.table_index = 0
    if empty_insert.table_index == 0:
        row_emp = 0
        col_emp = 0
        update_table(row_emp, col_emp, empty_insert.table_index, blanks)
    else:
        row_emp = (row_emp % int(rows)) #using the rows value inputted by the user
        if row_emp ==0:
            col_emp += 1
        update_table(row_emp, col_emp, empty_insert.table_index, blanks)
    empty_insert.table_index +=1

#update table for image_to_string, very similar to the image_to_data counterpart. Functions vertically instead of horizontally
def update_table(row, column, index, blanks):
    global row_emp , col_emp
    overflow = False
    if blanks > 0:
        for b in range(blanks):
            entries[row + b][column].config(state='normal')
            entries[row + b][column].insert(0,'')
            entries[row + b][column].config(state='disabled')
            if (row+b) == rows -1:
                column += 1
                col_emp +=1
                blanks -= (b+1)
                row = 0
                overflow = True
                break
        if overflow:
            for c in range(blanks):
                entries[row + c][column].config(state='normal')
                entries[row + c][column].insert(0, '')
                entries[row + c][column].config(state='disabled')
        empty_entry.delete(0, tk.END)
        value = data_test[index]
        entries[row+int(blanks)][column].config(state='normal')
        entries[row+int(blanks)][column].insert(0, value)
        entries[row+int(blanks)][column].config(state='disabled')
        row_emp = (row + int(blanks) +1) % rows

    else:
        value = data_test[index]
        entries[row][column].config(state='normal')
        entries[row][column].delete(0, 'end')
        entries[row][column].insert(0, value)
        entries[row][column].config(state='disabled')
        row_emp +=1
    if index < len(data_test):
        current_matrix_val.config(text=f'Current cell in table: {data_test[index + 1]}')
    else:
        current_matrix_val.config(text=f'End of table')

#exports the table by getting the values present in the table in the GUI and making it into pandas dataframe and then exporting it as an XLSX file. This saves it in the same directory that the program is stored
def export_table():
    final_data = []
    for row in range(len(entries)):
        temp_array = []
        for col in range(len(entries[0])):
            temp_array.append(entries[row][col].get())
        final_data.append(temp_array)
    df = pd.DataFrame(final_data)
    export_path = file_path[:-3]
    os.chdir("../")
    export_path = export_path + "xlsx"
    df.to_excel(export_path, index=False)
    messagebox.showinfo("Table exported", f"Table successfully exported into {export_path}")

#scrape function for image_to_string
def scrape(file_p):
    image = Image.open(file_p)
    extracted_text = pytesseract.image_to_string(image)
    return extracted_text

#scrape function for image_to_data
def scrape_data(file_p):
    image = Image.open(file_p)
    extracted_text = pytesseract.image_to_data(image,config='--psm 4', output_type=pytesseract.Output.DATAFRAME)
    return extracted_text

#helper function to remove the blank cells from image_to_string since it can be semi-inaccurate at predicting the empty cells
def remove_items(test_list, item):
    res = [i for i in test_list if i != item]
    return res


if __name__ == "__main__":
    try:
        os.makedirs("tmpImages", mode=0o777, exist_ok=False)
    except Exception as e:
        for file in os.listdir("tmpImages"):
            file_path = os.path.join("tmpImages", file)
            if os.path.isfile(file_path):
                os.remove(file_path)
    os.chdir("tmpImages")
    window = tk.Tk()
    window.title("SO-Scraper")
    window.geometry("1920x1080")
    selectFile = tk.Button(window, text="Upload File for Processing", command=selectFile)
    selectFile.grid(row=1, column=0, ipady=10)
    window.mainloop()
