import tkinter as tk
from tkinter import messagebox, simpledialog
import mysql.connector

# --- Custom Exceptions ---
class InvalidEnrollmentError(Exception): pass
class InvalidMarkError(Exception): pass
class InvalidSemesterError(Exception): pass

# --- Database Connection ---
try:
    my_db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="umang", 
        database="marksheet"
    )
   
    mycursor = my_db.cursor(buffered=True) 
except Exception as e:
    print(f"Error connecting to database: {e}")

# --- Functions ---

def clear_fields():
    e1.delete(0, tk.END); e2.delete(0, tk.END)
    enroll_entry.delete(0, tk.END); div_entry.delete(0, tk.END); sem_entry.delete(0, tk.END)
    m1.delete(0, tk.END); m2.delete(0, tk.END); m3.delete(0, tk.END); m4.delete(0, tk.END); m5.delete(0, tk.END)

def get_marks():
    try:
        marks = [float(m1.get()), float(m2.get()), float(m3.get()), float(m4.get()), float(m5.get())]
        for m in marks:
            if m < 0 or m > 100:
                raise InvalidMarkError("Marks must be between 0 and 100.")
        return marks
    except ValueError:
        raise InvalidMarkError("Please enter valid numbers for marks.")

def insert():
    try:
        fname, lname = e1.get(), e2.get()
        enrollment, division, semester = enroll_entry.get(), div_entry.get().upper(), sem_entry.get()
        if len(enrollment) != 14: raise InvalidEnrollmentError("Enrollment must be 14 digits.")
        marks = get_marks()

        sql = "INSERT INTO results(fname, lname, enrollment, division, semester, ds, laravel, c_language, java, python) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        mycursor.execute(sql, (fname, lname, enrollment, division, semester, *marks))
        my_db.commit()
        messagebox.showinfo("Success", "Record inserted successfully!")
        clear_fields()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def show():
    try:
        mycursor.execute("SELECT fname, lname, enrollment FROM results")
        rows = mycursor.fetchall() # બધો ડેટા એકસાથે લઈ લેવો
        if rows:
            display_text = "--- Registered Students ---\n\n"
            for r in rows:
                display_text += f"Name: {r[0]} {r[1]} | Enroll: {r[2]}\n"
            messagebox.showinfo("All Students", display_text)
        else:
            messagebox.showinfo("Info", "No records found.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def update():
    target_name = simpledialog.askstring("Update", "Enter First Name to update:")
    if not target_name: return
    try:
        marks = get_marks()
        sql = """UPDATE results SET enrollment=%s, division=%s, semester=%s, 
                 ds=%s, laravel=%s, c_language=%s, java=%s, python=%s WHERE fname=%s"""
        mycursor.execute(sql, (enroll_entry.get(), div_entry.get(), sem_entry.get(), *marks, target_name))
        my_db.commit()
        if mycursor.rowcount > 0:
            messagebox.showinfo("Success", f"Updated {target_name}")
            clear_fields()
        else:
            messagebox.showwarning("Warning", "No student found.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def delete():
    target_name = simpledialog.askstring("Delete", "Enter First Name to delete:")
    if target_name and messagebox.askyesno("Confirm", f"Delete {target_name}?"):
        try:
            mycursor.execute("DELETE FROM results WHERE fname = %s", (target_name,))
            my_db.commit()
            if mycursor.rowcount > 0:
                messagebox.showinfo("Deleted", f"Record of {target_name} deleted.")
                clear_fields()
            else:
                messagebox.showwarning("Error", "No record found.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

def show_result():
    target_name = simpledialog.askstring("Result", "Enter First Name:")
    if not target_name: return
    try:
        mycursor.execute("SELECT * FROM results WHERE fname = %s", (target_name,))
        row = mycursor.fetchone()
        if row:
            marks = row[5:10]
            subjects = ["DS", "Laravel", "C Lang", "Java", "Python"]
            total = sum(marks)
            per = (total / 500) * 100
            overall = "Pass" if all(m >= 30 for m in marks) else "Fail"
            report = f"Name: {row[0]} {row[1]}\nEnroll: {row[2]}\n" + "-"*30 + "\n"
            for sub, mk in zip(subjects, marks):
                report += f"{sub:10}: {mk} ({'P' if mk>=30 else 'F'})\n"
            report += "-"*30 + f"\nTotal: {total} | Per: {per:.2f}%\nResult: {overall}"
            result_label.config(text=report, fg="green" if overall=="Pass" else "red")
        else:
            messagebox.showerror("Error", "Student not found.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# --- GUI Setup ---
root = tk.Tk()
root.geometry("950x750")
root.title("Student Marksheet System")

header = tk.Label(root, text="STUDENT MARKSHEET", bg="black", fg="white", font=("Arial", 25, "bold"))
header.grid(row=0, column=0, columnspan=5, pady=10, sticky="nsew")

# Entries
tk.Label(root, text='First Name').grid(row=1, column=0); e1 = tk.Entry(root); e1.grid(row=2, column=0)
tk.Label(root, text='Last Name').grid(row=1, column=1); e2 = tk.Entry(root); e2.grid(row=2, column=1)
tk.Label(root, text='Enrollment No.').grid(row=3, column=0); enroll_entry = tk.Entry(root); enroll_entry.grid(row=4, column=0)
tk.Label(root, text='Division').grid(row=3, column=1); div_entry = tk.Entry(root); div_entry.grid(row=4, column=1)
tk.Label(root, text='Semester').grid(row=3, column=2); sem_entry = tk.Entry(root); sem_entry.grid(row=4, column=2)

# Marks
m_labels = ["DS Marks", "Laravel Marks", "C Marks", "Java Marks", "Python Marks"]
m_entries = []
for i, txt in enumerate(m_labels):
    tk.Label(root, text=txt).grid(row=5+i, column=0, sticky="w", padx=40)
    en = tk.Entry(root); en.grid(row=5+i, column=1, pady=2)
    m_entries.append(en)
m1, m2, m3, m4, m5 = m_entries

result_label = tk.Label(root, font=('Courier', 10, 'bold'), bd=2, relief="solid", width=40, height=12, bg="#ffffff", justify="left", anchor="nw", padx=10, pady=10)
result_label.grid(row=7, column=3, rowspan=5, padx=20)

# Buttons
tk.Button(root, text="Insert Record", bg="#4CAF50", fg="white", width=15, command=insert).grid(row=11, column=0, pady=10)
tk.Button(root, text="Update Record", bg="#FF9800", fg="white", width=15, command=update).grid(row=11, column=1, pady=10)
tk.Button(root, text="Delete Record", bg="#f44336", fg="white", width=15, command=delete).grid(row=12, column=0, pady=5)
tk.Button(root, text="Show All Students", bg="#2196F3", fg="white", width=15, command=show).grid(row=12, column=1, pady=5)
tk.Button(root, text="Show Final Result", bg="#673AB7", fg="white", font=('Arial', 12, 'bold'), width=25, command=show_result).grid(row=13, column=0, columnspan=2, pady=15)

root.mainloop()