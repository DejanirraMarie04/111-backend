from flask import Flask, jsonify, request, render_template
import sqlite3

app = Flask(__name__)

DB_NAME = "budget_manager.db"


def init_db():
    connection = sqlite3.connect(DB_NAME) # Open a connection to the D.B named 'budget_manager.db'
    cursor = connection.cursor() # Creates a cursor/tool that lets you send commands(SELECT,INSERT ...) to the D.B.
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT UNIQUE NOT NULL,
          password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT,
          description TEXT NOT NULL,
          amount INTEGER NOT NULL,
          date TEXT NOT NULL,
          category TEXT NOT NULL,
          user_id INTEGER,
          FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    connection.commit() # Save chages to the D.B.
    connection.close() # Close the connection to the D.B.


# @app.route('/api/health', methods=["GET"])
# def health_check():
#     return jsonify({
#       "status": "OK"
#     }), 200


@app.get('/api/health')
def health_check():
    return jsonify({
      "status": "OK"
    }), 200


# ----- USERS -----
# http://127.0.0.1:5000/api/users
@app.post('/api/users')
def register():
    new_user = request.get_json()
    print(new_user)

    username = new_user["username"]
    password = new_user["password"]

    connection = sqlite3.connect(DB_NAME) # Open a connection to the D.B named 'budget_manager.db'
    cursor = connection.cursor() # Creates a cursor/tool that lets you send commands(SELECT,INSERT ...) to the D.B.
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password)) # Executes SQL Statement
    connection.commit() # Save changes to the D.B.
    connection.close() # Close the connection to the D.B. 

    return jsonify({
      "success": True,
      "message": "User created successfully"
    }), 201

# GET http://127.0.0.1:5000/api/users/2
@app.get('/api/users/<int:user_id>')
def get_user_by_id(user_id):
    #logic here
    connection = sqlite3.connect(DB_NAME) # Open a connection to the D.B named 'budget_manager.db'
    connection.row_factory = sqlite3.Row # This allows us to access the columns by name instead of index  
    cursor = connection.cursor() # Creates a cursor/tool that lets you send commands(SELECT, INSERT ...) to the D.B.
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,)) # Executes SQL Statement
    row = cursor.fetchone() # Fetches the first row of the result set
    print(dict(row))

    return jsonify({
        "success": True,
        "message": "User retrieved successfully",
    }), 200





# GET http://127.0.0.1:5000/api/users/
@app.get('/api/users')
def get_users():
    # logic here
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute("SELECT id, username FROM users")
    rows = cursor.fetchall()
    print(rows)
    connection.close()

    users = []
    for row in rows:
        print(dict(row))
        users.append(dict(row))
    # users = []
    # for row in rows:
    #     user = {
    #         "id": row["id"],
    #         "username": row["username"]
    #     }
    #     users.append(user)

    return jsonify({
        "success": True,
        "message": "Users retrieved successfully",
        "data": users
    }), 200



# PUT http://127.0.0.1:5000/api/users/2
@app.put('/api/users/<int:user_id>')
def update_user(user_id):
    updated_user = request.get_json()
    username = updated_user["username"]
    password = updated_user["password"]

    connection = sqlite3.connect(DB_NAME) # Open a connection to the D.B named 'budget_manager.db'
    cursor = connection.cursor() # Creates a cursor/tool that lets you send commands(SELECT,INSERT ...) to the D.B.
    
    # VALIDATION: Check if the user exists before updating
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        connection.close()
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404
    
    cursor.execute("UPDATE users SET username = ?, password = ? WHERE id = ?", (username, password, user_id)) # Executes SQL Statement
    connection.commit() # Save changes to the D.B.
    connection.close() # Close the connection to the D.B.


    return jsonify({
        "success": True,
        "message": "User updated successfully"
    }), 200


# DELETE http://127.0.0.1:5000/api/users/2  
@app.delete('/api/users/<int:user_id>')
def delete_user(user_id):
    connection = sqlite3.connect(DB_NAME) # Open a connection to the D.B named 'budget_manager.db'
    cursor = connection.cursor() # Creates a cursor/tool that lets you send commands(SELECT, INSERT ...) to the D.B.
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,)) # Executes SQL Statement
    connection.commit() # Save changes to the D.B.
    connection.close() # Close the connection to the D.B. 

    return jsonify({
        "success": True,
        "message": "User deleted successfully"
    }), 200 

#----- EXPENSES -----
@app.post('/api/expenses')
def create_expense():
    new_expense = request.get_json()
    print(new_expense)

    title = new_expense["title"]
    description = new_expense["description"]
    amount = new_expense["amount"]
    date = new_expense["date"]
    category = new_expense["category"]
    user_id = new_expense["user_id"]

    connection = sqlite3.connect(DB_NAME) # Open a connection to the D.B named 'budget_manager.db'
    cursor = connection.cursor() # Creates a cursor/tool that lets you send commands(SELECT,INSERT ...) to the D.B.
    cursor.execute("""
        INSERT INTO expenses (title, description, amount, date, category, user_id) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, amount, date, category, user_id)) # Executes SQL Statement
    connection.commit() # Save changes to the D.B.
    connection.close() # Close the connection to the D.B. 

    return jsonify({
      "success": True,
      "message": "Expense created successfully"
    }), 201

#GET /api/expenses/
@app.get('/api/expenses')
def get_expenses():
    user_id = request.args.get('user_id')
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM expenses WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    print(rows)
    connection.close()

    expenses = []
    for row in rows:
        print(dict(row))
        expenses.append(dict(row))

    return jsonify({
        "success": True,
        "message": "Expenses retrieved successfully",
        "data": expenses
    }), 200   

#GET /api/expenses/1
@app.get('/api/expenses/<int:expense_id>')
def get_expense_by_id(expense_id):
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,))
    row = cursor.fetchone()
    print(dict(row))
    connection.close()

    if not row:
        return jsonify({
            "success": False,
            "message": "Expense not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Expense retrieved successfully",
        "data": dict(row)
    }), 200

# PUT /api/expenses/1
@app.put('/api/expenses/<int:expense_id>')
def update_expense(expense_id):
    updated_expense = request.get_json()
    title = updated_expense["title"]
    description = updated_expense["description"]
    amount = updated_expense["amount"]
    date = updated_expense["date"]
    category = updated_expense["category"]

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

# VALIDATION: Check if the expense exists before updating
    cursor.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,))
    row = cursor.fetchone()
    if not row:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Expense not found"
        }), 404

    cursor.execute("""
        UPDATE expenses 
        SET title = ?, description = ?, amount = ?, date = ?, category = ?
        WHERE id = ?
    """, (title, description, amount, date, category, expense_id))
    
    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Expense updated successfully"
    }), 200

# DELETE /api/expenses/1
@app.delete('/api/expenses/<int:expense_id>')
def delete_expense(expense_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Expense deleted successfully"
    }), 200 

#----- FRONTEND -----
# http://127.0.0.1:5000/home
@app.get('/')
@app.get('/index')
@app.get('/home')
def home():
    #Logic here
    my_name = "Dejanirra Ramirez"
    return render_template("index.html", name=my_name)


# about.html should render <h1>About Page</h1>
# send to the html a dictionary with your name, cohort and year
@app.get('/about')
def about():
    student_data = {
        "name": "Dejanirra Ramirez",
        "cohort": "65",
        "year": 2026
    }
    return render_template("about.html", student=student_data)

# contact.html should render <h1>Contact Page</h1>
# send to the html a dictionary with your contact information
@app.get('/contact')
def contact():
    contact_data = {
        "email": "dejanirra.ramirez@sdgku.edu",
        "phone": "(555) 397-4567",
        "address": "123 Main Street, Fresno, CA 93701"
    }
    return render_template("contact.html", contact=contact_data)





if __name__ == "__main__":
    init_db()
    app.run(debug=True)