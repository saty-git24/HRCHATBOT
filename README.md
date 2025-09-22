# HRCHATBOT

A full-stack HR assistant chatbot for employees to manage timesheets, leave balances, and HR queries via a conversational interface.

---

## Features

- **Employee Login & Signup**
- **Conversational Chatbot UI** for HR tasks (leave, timesheet, balance)
- **Leave Management** (request, check balance)
- **Timesheet Submission & Tracking**
- **Backend:** Flask & Rasa (NLP)
- **Persistent Storage:** SQLite
- **Frontend:** React

---

## Project Structure

```
HRCHATBOT/
├── backend/
│   ├── app.py
│   ├── models.py
│   ├── hrbot.db
│   ├── config.yml
│   ├── credentials.yml
│   ├── domain.yml
│   ├── endpoints.yml
│   ├── actions/
│   ├── data/
│   ├── models/
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── public/
│   └── src/
└── README.md
```
*Note: Some subdirectories and files may not be listed. Refer to the repository for complete structure.*

---

## Prerequisites

- **Python 3.8+**
- **Node.js 14+ & npm**
- **[Rasa](https://rasa.com/docs/rasa/installation/)**
- **pip** (Python package manager)

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/saty-git24/HRCHATBOT.git
cd HRCHATBOT
```

---

### 2. Backend Setup

#### a. Create and Activate a Virtual Environment

> Always activate your Python virtual environment before running backend or Rasa commands.

```bash
cd backend
python -m venv venv
# Activate venv:
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows
```

#### b. Install Python Dependencies

```bash
pip install flask flask-cors sqlalchemy rasa
```

#### c. Initialize the Database

```bash
python models.py
```
- This creates `hrbot.db` and populates it with demo users and data.

---

### 3. Frontend Setup

```bash
cd ../frontend
npm install
```

---

## How to Run the Project

You need **four separate terminals** for the full stack.  
**Backend and Rasa terminals must have the Python virtual environment activated.**

---

### **Terminal 1: Flask Backend API**

```bash
cd backend
source venv/bin/activate   # (activate venv!)
python app.py
```
- Runs at [http://localhost:5000](http://localhost:5000)

---

### **Terminal 2: Rasa Actions Server**

```bash
cd backend
source venv/bin/activate   # (activate venv!)
cd actions
rasa run actions
```
- Runs on port 5055 (default)

---

### **Terminal 3: Rasa Core/NLU Server**

```bash
cd backend
source venv/bin/activate   # (activate venv!)
rasa run --enable-api --cors "*" --debug
```
- Runs at [http://localhost:5005](http://localhost:5005)

---

> **You cannot run both Rasa servers (actions & core) in the same terminal.  
Each must run in its own window/tab with venv activated.**

---

### **Terminal 4: React Frontend**

```bash
cd frontend
npm start
```
- Runs at [http://localhost:3000](http://localhost:3000)

---

## Usage

1. Open [http://localhost:3000](http://localhost:3000) in your browser.
2. **Signup** or **Login** using the demo credentials below.
3. Interact with the HR chatbot for queries like:
    - "What is my leave balance?"
    - "Submit timesheet for today"
    - "Apply for sick leave"

---

## Demo Users

| Employee ID | Name   | Password |
|-------------|--------|----------|
| emp001      | Alice  | test123  |
| emp002      | Bob    | pass456  |

---

## Troubleshooting

- **CORS errors:** Make sure Flask is running with Flask-CORS enabled.
- **Chatbot not responding:** Ensure both Rasa servers are up, each in their own terminal.
- **Database not created:** Run `python models.py` inside an activated venv in `/backend`.
- **Port conflicts:** Make sure ports 3000, 5000, and 5005 are available.

---

## Customization

- Add/edit users, leave types in `backend/models.py`
- Extend Rasa actions in `backend/actions/actions.py`
- Tweak frontend UI in `frontend/src/Chatbot.js`

---

## Quick Start Summary

| Terminal   | Command(s)                                      | Notes                          |
|------------|-------------------------------------------------|--------------------------------|
| Terminal 1 | `python app.py`                                 | Flask backend (activate venv)  |
| Terminal 2 | `rasa run actions`                              | Rasa actions (activate venv)   |
| Terminal 3 | `rasa run --enable-api --cors \"*\" --debug`    | Rasa core (activate venv)      |
| Terminal 4 | `npm start`                                     | React frontend (no venv)       |

---

## License

MIT

---

## Credits

- Built by [saty-git24](https://github.com/saty-git24)
- Powered by Flask, React, Rasa, and SQLite
