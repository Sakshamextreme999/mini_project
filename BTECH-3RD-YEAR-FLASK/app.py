from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Required for session management

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Gupta@123',
    'database': 'flask_db'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**db_config)
        if connection.is_connected():
            return connection
    except Error as e:
        print("Error connecting to MySQL:", e)
    return None

@app.route('/')
def index():
    return render_template('index.html')  # Optional homepage

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute("INSERT INTO users (user_name, password) VALUES (%s, %s)", (username, password))
                connection.commit()
                return f"user registered succesfully"
            except Error as e:
                return f"Error: {e}"
            finally:
                cursor.close()
                connection.close()
        else:
            return "Failed to connect to the database."
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE user_name = %s AND password = %s", (username, password))
            user = cursor.fetchone()
            cursor.fetchall()
            cursor.close()
            connection.close()

            if user:
                session['username'] = user['user_name']
                return redirect(url_for('dashboard'))
            else:
                return "Invalid credentials. Try again."
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username =session['username'])
    else:
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)