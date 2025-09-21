from sqlalchemy import (
    create_engine, Column, String, Integer, Float, ForeignKey, Date
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import date

Base = declarative_base()

# 👤 Users Table
class User(Base):
    __tablename__ = 'users'
    employee_id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    password = Column(String, nullable=False)

    leave_balances = relationship("LeaveBalance", back_populates="user")
    timesheets = relationship("Timesheet", back_populates="user")


# 🏷️ Leave Types Table
class LeaveType(Base):
    __tablename__ = 'leave_types'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=False, nullable=False)

    leave_balances = relationship("LeaveBalance", back_populates="leave_type")


# 📊 Leave Balances Table
class LeaveBalance(Base):
    __tablename__ = 'leave_balances'
    id = Column(Integer, primary_key=True)
    employee_id = Column(String, ForeignKey('users.employee_id'))
    leave_type_id = Column(Integer, ForeignKey('leave_types.id'))
    balance = Column(Float, nullable=False)

    user = relationship("User", back_populates="leave_balances")
    leave_type = relationship("LeaveType", back_populates="leave_balances")


# ⏱️ Timesheets Table
class Timesheet(Base):
    __tablename__ = 'timesheets'
    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(String, ForeignKey('users.employee_id'))
    date = Column(Date, nullable=False)
    hours_worked = Column(Float, nullable=False)
    task_description = Column(String)

    user = relationship("User", back_populates="timesheets")


# 🔧 Database Engine & Session
engine = create_engine('sqlite:///hrbot.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# 🎯 Default leave types with upper limits
DEFAULT_LEAVES = {
    "Sick Leave": 12,
    "Casual Leave": 10,
    "Annual Leave": 15,
    "Emergency Leave": 5
}

# 🏗️ Initialize leave types
def init_leave_types():
    for name in DEFAULT_LEAVES:
        exists = session.query(LeaveType).filter_by(name=name).first()
        if not exists:
            session.add(LeaveType(name=name))
    session.commit()


# 👤 Create new user with default leave balances
def create_user_with_balances(employee_id, name, password):
    if session.query(User).filter_by(employee_id=employee_id).first():
        print(f"⚠️ User {employee_id} already exists.")
        return

    user = User(employee_id=employee_id, name=name, password=password)
    session.add(user)
    session.commit()

    for leave_name, balance in DEFAULT_LEAVES.items():
        leave_type = session.query(LeaveType).filter_by(name=leave_name).first()
        if leave_type:
            lb = LeaveBalance(
                employee_id=employee_id,
                leave_type_id=leave_type.id,
                balance=balance
            )
            session.add(lb)
    session.commit()
    print(f"✅ Created user {employee_id} with default leave balances.")


# 🧪 Add dummy timesheet entries
def add_dummy_timesheets():
    if session.query(Timesheet).first():
        print("ℹ️ Timesheets already exist — skipping.")
        return

    dummy_sheets = [
        Timesheet(
            employee_id="emp001",
            date=date(2025, 7, 3),
            hours_worked=8,
            task_description="Built Flask login API"
        ),
        Timesheet(
            employee_id="emp001",
            date=date(2025, 7, 4),
            hours_worked=6,
            task_description="Worked on leave chatbot logic"
        ),
        Timesheet(
            employee_id="emp002",
            date=date(2025, 7, 3),
            hours_worked=7.5,
            task_description="Frontend layout and chatbot UI"
        ),
        Timesheet(
            employee_id="emp002",
            date=date(2025, 7, 5),
            hours_worked=4,
            task_description="Bug fixes and styling"
        )
    ]
    session.add_all(dummy_sheets)
    session.commit()
    print("✅ Dummy timesheets inserted.")


# 🏁 Run Once for Initialization
if __name__ == "__main__":
    init_leave_types()
    create_user_with_balances("emp001", "Alice", "test123")
    create_user_with_balances("emp002", "Bob", "pass456")
    add_dummy_timesheets()
