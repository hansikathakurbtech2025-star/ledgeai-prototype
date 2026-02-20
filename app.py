from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import sqlite3

app = Flask(__name__)
CORS(app)

# Configure Gemini
genai.configure(api_key="AIzaSyDcKGINFmhOUn3JGTuyiNDTsBDEOL2rA7U")  # or rely on environment variable
model = genai.GenerativeModel("gemini-2.0-flash")


app = Flask(__name__)
CORS(app)

# --- Database setup ---
def init_db():
    conn = sqlite3.connect('ledgeai.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, name TEXT, email TEXT, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses
                 (id INTEGER PRIMARY KEY, user_id INTEGER, amount REAL, category TEXT, date TEXT)''')
    conn.commit()
    conn.close()

init_db()

# --- Routes ---
@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    conn = sqlite3.connect('ledgeai.db')
    c = conn.cursor()
    c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
              (data['name'], data['email'], data['password']))
    conn.commit()
    conn.close()
    return jsonify({"message": "User registered successfully!"})

@app.route('/expenses', methods=['POST'])
def add_expense():
    data = request.json
    conn = sqlite3.connect('ledgeai.db')
    c = conn.cursor()
    c.execute("INSERT INTO expenses (user_id, amount, category, date) VALUES (?, ?, ?, ?)",
              (data['user_id'], data['amount'], data['category'], data['date']))
    conn.commit()
    conn.close()
    return jsonify({"message": "Expense added!"})

@app.route('/expenses/<int:user_id>', methods=['GET'])
def get_expenses(user_id):
    conn = sqlite3.connect('ledgeai.db')
    c = conn.cursor()
    c.execute("SELECT * FROM expenses WHERE user_id=?", (user_id,))
    rows = c.fetchall()
    conn.close()
    return jsonify(rows)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data['message']

    response = model.generate_content(user_message)

    return jsonify({"reply": response.text})

if __name__ == '__main__':
    # '0.0.0.0' tells Flask to listen to OTHER laptops on the Wi-Fi
    app.run(host='0.0.0.0', port=5000, debug=True)