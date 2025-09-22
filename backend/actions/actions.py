from typing import Dict, Text, Any, List
from rasa_sdk import Tracker, FormValidationAction, Action
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, FollowupAction
#from rasa_sdk.forms import FormAction
import re
import random
from datetime import datetime, timedelta

# -------------------------
# Leave Balance Mock Database
# -------------------------
LEAVE_BALANCES = {
    "annual leave": 10,
    "sick leave": 8,
    "casual leave": 5,
    "emergency leave": 5,
    "maternity leave": 90,
    "paternity leave": 15,
    "vacation": 10,
    "medical leave": 10
}

# -------------------------
# Enhanced Form Validation
# -------------------------

class ValidateLeaveForm(FormValidationAction):
    def name(self) -> Text:
        return "validate_leave_form"

    def validate_leave_type(self, slot_value: Any, dispatcher: CollectingDispatcher,
                            tracker: Tracker, domain: Dict) -> Dict:
        """Strictly validate leave type with predefined options"""
        valid_types = [
            "sick leave", "annual leave", "casual leave", "emergency leave", 
            "maternity leave", "paternity leave", "vacation", "medical leave"
        ]
        
        if slot_value and slot_value.strip().lower() in valid_types:
            return {"leave_type": slot_value.strip().lower()}
        
        dispatcher.utter_message(
            text=f"❌ '{slot_value}' is not a valid leave type. Please specify one of: {', '.join(valid_types)}."
        )
        return {"leave_type": None}

    def validate_from_date(self, slot_value: Any, dispatcher: CollectingDispatcher,
                           tracker: Tracker, domain: Dict) -> Dict:
        """Enhanced date validation with relative date support"""
        if not slot_value:
            return {"from_date": None}
        
        # Handle common date formats
        date_str = slot_value.strip().lower()
        
        # Convert relative dates
        if date_str in ["today", "tomorrow"]:
            if date_str == "today":
                actual_date = datetime.now().strftime("%Y-%m-%d")
            else:  # tomorrow
                actual_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            return {"from_date": actual_date}
        
        # Validate YYYY-MM-DD format
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
            try:
                input_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                today = datetime.now().date()
                if input_date < today:
                    dispatcher.utter_message(
                        text="⚠️ Warning: You're applying for a past date. Is this correct?"
                    )
                return {"from_date": date_str}
            except ValueError:
                pass
        
        dispatcher.utter_message(
            text="❌ Please use format YYYY-MM-DD, or say 'today'/'tomorrow' for start date."
        )
        return {"from_date": None}

    def validate_to_date(self, slot_value: Any, dispatcher: CollectingDispatcher,
                         tracker: Tracker, domain: Dict) -> Dict:
        """Validate end date with logic checks"""
        if not slot_value:
            return {"to_date": None}
        
        date_str = slot_value.strip().lower()
        from_date = tracker.get_slot("from_date")
        
        # Convert relative dates
        if date_str in ["today", "tomorrow"]:
            if date_str == "today":
                actual_date = datetime.now().strftime("%Y-%m-%d")
            else:
                actual_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            date_str = actual_date
        
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
            # Check if end date is after start date
            if from_date:
                try:
                    start_date = datetime.strptime(from_date, "%Y-%m-%d").date()
                    end_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    
                    if end_date < start_date:
                        dispatcher.utter_message(
                            text="❌ End date cannot be before start date."
                        )
                        return {"to_date": None}
                    
                    # Calculate days
                    days = (end_date - start_date).days + 1
                    dispatcher.utter_message(
                        text=f"📅 Total leave days: {days}"
                    )
                    
                except ValueError:
                    pass
            
            return {"to_date": date_str}
        
        dispatcher.utter_message(
            text="❌ Please use format YYYY-MM-DD, or say 'today'/'tomorrow' for end date."
        )
        return {"to_date": None}

    def validate_reason(self, slot_value: Any, dispatcher: CollectingDispatcher,
                        tracker: Tracker, domain: Dict) -> Dict:
        """Enhanced reason validation"""
        if not slot_value or slot_value.strip().lower() in ["no", "none", "na", "n/a", "nothing", "", "skip"]:
            return {"reason": "No reason provided"}
        
        if len(slot_value.strip()) < 3:
            dispatcher.utter_message(
                text="❌ Please provide a more detailed reason (at least 3 characters)."
            )
            return {"reason": None}
            
        return {"reason": slot_value.strip()}

# -------------------------
# Enhanced Timesheet Validation
# -------------------------

class ValidateTimesheetForm(FormValidationAction):
    def name(self) -> Text:
        return "validate_timesheet_form"

    def validate_date(self, slot_value: Any, dispatcher: CollectingDispatcher,
                      tracker: Tracker, domain: Dict) -> Dict:
        """Enhanced date validation for timesheet"""
        if not slot_value:
            return {"date": None}
        
        date_str = slot_value.strip().lower()
        
        # Handle relative dates
        if date_str in ["today", "yesterday"]:
            if date_str == "today":
                actual_date = datetime.now().strftime("%Y-%m-%d")
            else:  # yesterday
                actual_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            return {"date": actual_date}
        
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
            # Check if date is not too far in the future
            try:
                input_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                today = datetime.now().date()
                if input_date > today:
                    dispatcher.utter_message(
                        text="⚠️ Warning: You're logging timesheet for a future date."
                    )
                elif (today - input_date).days > 30:
                    dispatcher.utter_message(
                        text="⚠️ Warning: You're logging timesheet for a date older than 30 days."
                    )
                return {"date": date_str}
            except ValueError:
                pass
        
        dispatcher.utter_message(
            text="❌ Date must be in format YYYY-MM-DD, or say 'today'/'yesterday'."
        )
        return {"date": None}

    def validate_hours(self, slot_value: Any, dispatcher: CollectingDispatcher,
                       tracker: Tracker, domain: Dict) -> Dict:
        """Enhanced hours validation with common formats"""
        if not slot_value:
            return {"hours": None}
        
        # Handle text inputs like "half day"
        if isinstance(slot_value, str):
            text_input = slot_value.strip().lower()
            if text_input in ["half day", "half", "4"]:
                return {"hours": 4.0}
            elif text_input in ["full day", "full", "8"]:
                return {"hours": 8.0}
        
        try:
            hours = float(slot_value)
            if 0 <= hours <= 24:
                if hours > 12:
                    dispatcher.utter_message(
                        text=f"⚠️ {hours} hours seems like a long day. Please confirm."
                    )
                return {"hours": hours}
            else:
                dispatcher.utter_message(
                    text="❌ Hours must be between 0 and 24."
                )
                return {"hours": None}
        except (ValueError, TypeError):
            dispatcher.utter_message(
                text="❌ Please enter a valid number for hours (e.g., 8, 4.5, or 'half day')."
            )
            return {"hours": None}

    def validate_task(self, slot_value: Any, dispatcher: CollectingDispatcher,
                      tracker: Tracker, domain: Dict) -> Dict:
        """Enhanced task validation"""
        if not slot_value or not slot_value.strip():
            dispatcher.utter_message(
                text="❌ Task description is required. Examples: 'coding', 'meetings', 'bug fixes'."
            )
            return {"task": None}
        
        if len(slot_value.strip()) < 3:
            dispatcher.utter_message(
                text="❌ Please provide a more detailed task description (at least 3 characters)."
            )
            return {"task": None}
            
        return {"task": slot_value.strip()}

# -------------------------
# Enhanced Action Classes
# -------------------------

class ActionSubmitLeave(Action):
    def name(self) -> Text:
        return "action_submit_leave"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        leave_type = tracker.get_slot("leave_type")
        from_date = tracker.get_slot("from_date")
        to_date = tracker.get_slot("to_date")
        reason = tracker.get_slot("reason")

        # Calculate leave days
        try:
            start_date = datetime.strptime(from_date, "%Y-%m-%d").date()
            end_date = datetime.strptime(to_date, "%Y-%m-%d").date()
            days = (end_date - start_date).days + 1
            
            # Check leave balance
            available_balance = LEAVE_BALANCES.get(leave_type, 0)
            
            if days > available_balance:
                dispatcher.utter_message(
                    text=f"❌ Leave Application Rejected!\n"
                         f"📋 Requested Days: {days}\n"
                         f"📊 Available Balance: {available_balance} days\n"
                         f"⚠️ Insufficient leave balance for {leave_type}.\n"
                         f"Please apply for fewer days or check your leave balance."
                )
                return [SlotSet(slot, None) for slot in ["leave_type", "from_date", "to_date", "reason"]]
            
            # Generate a mock leave ID
            leave_id = f"LV{random.randint(1000, 9999)}"
            
            # Update leave balance (in real implementation, this would be in database)
            LEAVE_BALANCES[leave_type] = available_balance - days
            
            dispatcher.utter_message(
                text=f"✅ Leave Application Approved!\n"
                     f"📋 Leave ID: {leave_id}\n"
                     f"📅 Dates: {from_date} to {to_date} ({days} days)\n"
                     f"🏷️ Type: {leave_type}\n"
                     f"📝 Reason: {reason}\n"
                     f"📊 Remaining Balance: {LEAVE_BALANCES[leave_type]} days\n"
                     f"✅ Status: Approved\n\n"
                     f"You'll receive an email confirmation shortly."
            )
            
        except ValueError:
            dispatcher.utter_message(
                text=f"✅ Leave application submitted for {leave_type} from {from_date} to {to_date}."
            )

        return [SlotSet(slot, None) for slot in ["leave_type", "from_date", "to_date", "reason"]]

class ActionSubmitTimesheet(Action):
    def name(self) -> Text:
        return "action_submit_timesheet"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        date = tracker.get_slot("date")
        hours = tracker.get_slot("hours")
        task = tracker.get_slot("task")

        # Generate mock timesheet ID
        ts_id = f"TS{random.randint(1000, 9999)}"
        
        # Validate working hours
        if hours > 8:
            status = "Submitted for Review (Overtime)"
            note = "⚠️ Overtime hours detected. Manager approval required."
        else:
            status = "Approved"
            note = "✅ Timesheet automatically approved."
        
        dispatcher.utter_message(
            text=f"📝 Timesheet Logged Successfully!\n"
                 f"🆔 Timesheet ID: {ts_id}\n"
                 f"📅 Date: {date}\n"
                 f"⏰ Hours: {hours}\n"
                 f"🔧 Task: {task}\n"
                 f"📊 Status: {status}\n"
                 f"{note}"
        )

        return [SlotSet(slot, None) for slot in ["date", "hours", "task"]]

class ActionCheckLeaveBalance(Action):
    def name(self) -> Text:
        return "action_check_leave_balance"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Display current leave balances
        balance_text = "🗓️ Your Current Leave Balance:\n"
        total_balance = 0
        
        for leave_type, balance in LEAVE_BALANCES.items():
            balance_text += f"📅 {leave_type.title()}: {balance} days\n"
            total_balance += balance
        
        balance_text += f"💡 Total Available: {total_balance} days"
        
        dispatcher.utter_message(text=balance_text)
        return []

class ActionCheckTimesheetStatus(Action):
    def name(self) -> Text:
        return "action_check_timesheet_status"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        # Get date from user input or use current date
        date = None
        
        # Check if date entity was captured in the latest message
        latest_message = tracker.latest_message
        if latest_message and 'entities' in latest_message:
            for entity in latest_message['entities']:
                if entity['entity'] == 'date':
                    date = entity['value']
                    break
        
        # If no date found, use today's date
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
            dispatcher.utter_message(
                text=f"📅 Showing timesheet status for today ({date}):"
            )

        # Handle relative dates
        if date.lower() in ["today", "yesterday"]:
            if date.lower() == "today":
                date = datetime.now().strftime("%Y-%m-%d")
            else:
                date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

        # Validate date format
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            dispatcher.utter_message(
                text="❌ Please use format YYYY-MM-DD for the date."
            )
            return []

        # Mock timesheet data
        hours_logged = random.choice([0, 4, 6, 8, 8.5])
        status = random.choice(["Pending Review", "Approved", "Needs Revision"])
        task_summary = random.choice([
            "Development work, Bug fixes",
            "Client meetings, Documentation", 
            "Testing, Code review",
            "Project planning, Team meetings"
        ])

        if hours_logged == 0:
            dispatcher.utter_message(
                text=f"📊 Timesheet Status for {date}:\n"
                     f"⏰ Hours Logged: {hours_logged} (Missing Entry)\n"
                     f"❗ Please log your timesheet for this date."
            )
        else:
            dispatcher.utter_message(
                text=f"📊 Timesheet Status for {date}:\n"
                     f"⏰ Hours Logged: {hours_logged}\n"
                     f"🔧 Tasks: {task_summary}\n"
                     f"✅ Status: {status}"
            )
        
        return []