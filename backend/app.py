from flask import Flask, request, jsonify
from flask_cors import CORS
from models import User, session

app = Flask(__name__)
CORS(app, supports_credentials=True)
  # Allows requests from React frontend

@app.route('/')
def home():
    return "HR Chatbot Backend Running"

# @app.route('/signup', methods=['POST'])
# def signup():
#     data = request.json
#     if session.query(User).filter_by(employee_id=data['employee_id']).first():
#         return jsonify({"success": False, "message": "User already exists"})

#     user = User(employee_id=data['employee_id'], password=data['password'])
#     session.add(user)
#     session.commit()
#     return jsonify({"success": True})

# In app.py

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    if session.query(User).filter_by(employee_id=data['employee_id']).first():
        return jsonify({"success": False, "message": "User already exists"})

    # FIX THIS LINE to include the name
    user = User(
        employee_id=data['employee_id'],
        name=data['name'], # <-- ADD THIS LINE
        password=data['password']
    )
    session.add(user)
    session.commit()
    return jsonify({"success": True})

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    emp_id = data.get('employee_id')
    password = data.get('password')

    if not emp_id or not password:
        return jsonify({"success": False, "message": "Missing credentials"}), 400

    user = session.query(User).filter_by(employee_id=emp_id).first()

    if user and user.password == password:
        return jsonify({"success": True, "user_id": user.employee_id})
    else:
        return jsonify({"success": False, "message": "Invalid credentials"})

if __name__ == "__main__":
    app.run(port=5000, debug=True)
