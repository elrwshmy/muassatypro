# muassatypro_final_v5.py
import os
import sqlite3
import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from fpdf import FPDF
from kivy.properties import StringProperty, BooleanProperty
from kivy.properties import ObjectProperty # تم إضافتها

# Try to import firebase_admin (optional). If not available we'll run offline.
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_LIB = True
except Exception:
    FIREBASE_LIB = False

# ---------- Config ----------
Window.size = (360, 640)
DB_FILE = "muassatypro.db"
PDF_DIR = "pdfs"
FIREBASE_KEY = "firebase_key.json"  # put your key here to enable online mode

# ---------- Fonts registration (optional) ----------
# يجب أن تكون هذه الخطوط موجودة في مجلد "fonts"
try:
    LabelBase.register(name="Roboto", fn_regular="fonts/Roboto-Regular.ttf")
except Exception:
    pass
try:
    LabelBase.register(name="NotoDevanagari", fn_regular="fonts/NotoSansDevanagari-Regular.ttf")
except Exception:
    pass

# ---------- Localization / Translation Dictionaries ----------
LANGS = {
    "en": {
        "choose_lang": "Choose Language / اختر اللغة",
        "english": "English",
        "hindi": "हिंदी",
        "arabic": "عربي",
        "login": "Login / تسجيل الدخول",
        "emp_hr_username": "Employee Number or HR username",
        "password": "Password",
        "emp_login": "Employee Login",
        "hr_login": "HR Login",
        "check_in": "Check In",
        "check_out": "Check Out",
        "show_salary": "Show Monthly Salary",
        "generate_pdf": "Generate PDF Salary",
        "go_hr_panel": "Go to HR Panel",
        "logout": "Logout",
        "hr_panel": "HR Panel - Manage Employees",
        "refresh": "Refresh",
        "back": "Back",
        "add_employee_title": "Add Employee",
        "emp_number": "Employee Number",
        "name": "Name",
        "basic_salary": "Basic Salary",
        "allowances": "Allowances",
        "visa_expiry": "Visa Expiry (YYYY-MM-DD)",
        "ticket_date": "Ticket Date (YYYY-MM-DD)",
        "save": "Save",
        "fill_required": "Fill required fields",
        "done": "Done",
        "employee_added": "Employee added",
        "emp_exists": "Employee number already exists",
        "not_logged_in": "Not logged in",
        "no_checkin": "No check-in record today",
        "salary_not_found": "Salary not found",
        "pdf_failed": "PDF generation failed",
        "hr_access_required": "HR access required",
        "login_failed": "Login failed",
        "monthly_pdf_notice": "Auto payroll day (11) — monthly PDFs will be generated.",
        "error": "Error",
        "saved": "Saved"
    },
    "ar": {
        "choose_lang": "اختر اللغة / Choose Language",
        "english": "الإنجليزية",
        "hindi": "الهندية",
        "arabic": "العربية",
        "login": "تسجيل الدخول",
        "emp_hr_username": "رقم الموظف أو اسم مستخدم المدير",
        "password": "كلمة المرور",
        "emp_login": "دخول الموظف",
        "hr_login": "دخول المدير",
        "check_in": "تسجيل الدخول",
        "check_out": "تسجيل الخروج",
        "show_salary": "عرض الراتب الشهري",
        "generate_pdf": "توليد كشف الراتب PDF",
        "go_hr_panel": "لوحة تحكم المدير",
        "logout": "تسجيل الخروج",
        "hr_panel": "لوحة المدير - إدارة الموظفين",
        "refresh": "تحديث",
        "back": "رجوع",
        "add_employee_title": "إضافة موظف",
        "emp_number": "رقم الموظف",
        "name": "الاسم",
        "basic_salary": "الراتب الأساسي",
        "allowances": "البدلات",
        "visa_expiry": "انتهاء التأشيرة (YYYY-MM-DD)",
        "ticket_date": "تاريخ التذكرة (YYYY-MM-DD)",
        "save": "حفظ",
        "fill_required": "املأ الحقول المطلوبة",
        "done": "تم",
        "employee_added": "تمت إضافة الموظف",
        "emp_exists": "رقم الموظف موجود بالفعل",
        "not_logged_in": "لم يتم تسجيل الدخول",
        "no_checkin": "لا يوجد تسجيل دخول لهذا اليوم",
        "salary_not_found": "الراتب غير موجود",
        "pdf_failed": "فشل توليد ملف PDF",
        "hr_access_required": "يتطلب صلاحية المدير",
        "login_failed": "فشل تسجيل الدخول",
        "monthly_pdf_notice": "اليوم هو يوم صرف الرواتب (11) — سيتم توليد ملفات PDF الشهرية.",
        "error": "خطأ",
        "saved": "تم الحفظ"
    },
    "hi": {
        "choose_lang": "Choose Language / भाषा चुनें",
        "english": "English",
        "hindi": "हिंदी",
        "arabic": "अरबी",
        "login": "Login / प्रवेश",
        "emp_hr_username": "कर्मचारी संख्या या एचआर उपयोगकर्ता नाम",
        "password": "पासवर्ड",
        "emp_login": "कर्मचारी लॉगिन",
        "hr_login": "एचआर लॉगिन",
        "check_in": "चेक-इन",
        "check_out": "चेक-आउट",
        "show_salary": "मासिक वेतन दिखाएं",
        "generate_pdf": "वेतन पर्ची PDF बनाएं",
        "go_hr_panel": "एचआर पैनल पर जाएं",
        "logout": "लॉग आउट",
        "hr_panel": "एचआर पैनल - कर्मचारी प्रबंधित करें",
        "refresh": "ताज़ा करें",
        "back": "वापस",
        "add_employee_title": "कर्मचारी जोड़ें",
        "emp_number": "कर्मचारी संख्या",
        "name": "नाम",
        "basic_salary": "मूल वेतन",
        "allowances": "भत्ते",
        "visa_expiry": "वीज़ा समाप्ति (YYYY-MM-DD)",
        "ticket_date": "टिकट की तारीख (YYYY-MM-DD)",
        "save": "सहेजें",
        "fill_required": "आवश्यक फ़ील्ड भरें",
        "done": "हो गया",
        "employee_added": "कर्मचारी जोड़ा गया",
        "emp_exists": "कर्मचारी संख्या पहले से मौजूद है",
        "not_logged_in": "लॉग इन नहीं है",
        "no_checkin": "आज कोई चेक-इन रिकॉर्ड नहीं है",
        "salary_not_found": "वेतन नहीं मिला",
        "pdf_failed": "पीडीएफ निर्माण विफल",
        "hr_access_required": "एचआर एक्सेस आवश्यक है",
        "login_failed": "लॉगिन विफल",
        "monthly_pdf_notice": "ऑटो पेरोल दिवस (11) — मासिक पीडीएफ़ जेनरेट किए जाएंगे।",
        "error": "त्रुटि",
        "saved": "सहेजा गया"
    }
}

# 💡 دالة للحصول على النص المترجم
def _get_text_func(key, lang="en"):
    # إذا كانت اللغة المختارة غير موجودة، عُد إلى الإنجليزية
    return LANGS.get(lang, LANGS['en']).get(key, LANGS['en'].get(key, key))

# -------------------------------------------------------------
# 🌟 CustomScreenManager: حذف دالة get_text
# -------------------------------------------------------------
class CustomScreenManager(ScreenManager):
    # استخدام Kivy Properties
    language = StringProperty("en")
    is_hr_logged_in = BooleanProperty(False)
    # لا توجد دالة get_text هنا بعد الآن
# -------------------------------------------------------------

# ---------- Firebase init (optional) ----------
firebase_online = False
db = None
if FIREBASE_LIB and os.path.exists(FIREBASE_KEY):
    try:
        cred = credentials.Certificate(FIREBASE_KEY)
        firebase_admin.initialize_app(cred)
        db = firestore.client()
        firebase_online = True
        print("Firebase: online")
    except Exception as e:
        firebase_online = False
        print("Firebase init error:", e)
else:
    if FIREBASE_LIB:
        print("Firebase key not found — running offline.")
    else:
        print("firebase_admin library not available — running offline.")

# ---------- Database setup & migration ----------
def init_db_and_migrate():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # create employees table if not exists (schema includes new columns)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_number TEXT UNIQUE,
        name TEXT,
        password TEXT,
        basic_salary REAL,
        allowances REAL,
        visa_expiry TEXT,
        ticket_date TEXT
    )
    """)
    # create attendance table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_number TEXT,
        checkin TEXT,
        checkout TEXT,
        shift_type TEXT,
        overtime_hours REAL,
        work_date TEXT
    )
    """)
    # notifications table to record daily/monthly actions
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key TEXT,
        message TEXT,
        created_at TEXT
    )
    """)

    # Migrate old columns (if user had older db without basic_salary etc.)
    optional_cols = [
        ("basic_salary", "REAL"),
        ("allowances", "REAL"),
        ("overtime_hours", "REAL"),
        ("visa_expiry", "TEXT"),
        ("ticket_date", "TEXT")
    ]
    for col, ctype in optional_cols:
        try:
            cur.execute(f"ALTER TABLE employees ADD COLUMN {col} {ctype}")
        except Exception:
            pass

    # add a demo employee if none exists
    cur.execute("SELECT * FROM employees WHERE emp_number='1001'")
    if not cur.fetchone():
        cur.execute("""
            INSERT INTO employees (emp_number, name, password, basic_salary, allowances, visa_expiry, ticket_date)
            VALUES ('1001', 'Mohamed Ahmed', '000000', 1050, 450, '2026-01-01', '2025-12-15')
        """)

    conn.commit()
    conn.close()

init_db_and_migrate()

# ---------- Payroll calculation ----------
def calculate_salary(emp_number, month=None, year=None):
    """
    Calculates salary for given employee for given month/year.
    """
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT name, basic_salary, allowances FROM employees WHERE emp_number=?", (emp_number,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None
    name, basic_salary, allowances = row

    today = datetime.date.today()
    if month is None or year is None:
        month, year = today.month, today.year

    # month range
    start = datetime.date(year, month, 1)
    if month == 12:
        end = datetime.date(year, 12, 31)
    else:
        end = (datetime.date(year, month + 1, 1) - datetime.timedelta(days=1))

    cur.execute("""
        SELECT work_date, overtime_hours FROM attendance
        WHERE emp_number=? AND work_date BETWEEN ? AND ?
    """, (emp_number, start.isoformat(), end.isoformat()))
    recs = cur.fetchall()
    conn.close()

    present_days = len(set([r[0] for r in recs]))
    total_days = 30
    absent_days = max(0, total_days - present_days)

    daily_basic = basic_salary / total_days
    daily_allowances = allowances / total_days
    absence_deduction = absent_days * (daily_basic + daily_allowances)

    hourly_rate = basic_salary / total_days / 8.0  # basic only

    total_overtime_raw = 0.0
    total_overtime_effective = 0.0
    for work_date_str, overtime_hours in recs:
        overtime_hours = float(overtime_hours or 0)
        total_overtime_raw += overtime_hours
        # determine weekday from work_date
        try:
            wd = datetime.datetime.strptime(work_date_str, "%Y-%m-%d").weekday()
        except Exception:
            wd = 0
        multiplier = 1.5 if wd == 6 else 1.25  # Sunday=6
        total_overtime_effective += overtime_hours * multiplier

    overtime_pay = total_overtime_effective * hourly_rate
    total_salary = basic_salary + allowances + overtime_pay - absence_deduction

    return {
        "emp_number": emp_number,
        "name": name,
        "basic_salary": basic_salary,
        "allowances": allowances,
        "present_days": present_days,
        "absent_days": absent_days,
        "absence_deduction": round(absence_deduction, 2),
        "overtime_hours_raw": round(total_overtime_raw, 2),
        "overtime_hours_effective": round(total_overtime_effective, 2),
        "overtime_pay": round(overtime_pay, 2),
        "total_salary": round(total_salary, 2),
        "month": month,
        "year": year
    }

# ---------- PDF generation ----------
def generate_salary_pdf(emp_number, month=None, year=None):
    info = calculate_salary(emp_number, month, year)
    if not info:
        return None
    # fetch attendance details for the month
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    m = info["month"]; y = info["year"]
    start = datetime.date(y, m, 1)
    if m == 12:
        end = datetime.date(y, 12, 31)
    else:
        end = datetime.date(y, m + 1, 1) - datetime.timedelta(days=1)
    cur.execute("""
        SELECT work_date, checkin, checkout, overtime_hours
        FROM attendance
        WHERE emp_number=? AND work_date BETWEEN ? AND ?
        ORDER BY work_date
    """, (emp_number, start.isoformat(), end.isoformat()))
    att = cur.fetchall()
    cur.execute("SELECT visa_expiry, ticket_date FROM employees WHERE emp_number=?", (emp_number,))
    r = cur.fetchone()
    conn.close()
    visa = r[0] if r else ""
    ticket = r[1] if r else ""

    os.makedirs(PDF_DIR, exist_ok=True)
    filename = f"{emp_number}_salary_{y}_{m:02d}.pdf"
    path = os.path.join(PDF_DIR, filename)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 8, f"Salary Slip - {info['name']} ({info['emp_number']})", ln=True)
    pdf.ln(4)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 7, f"Month: {datetime.date(y, m, 1).strftime('%B %Y')}", ln=True)
    pdf.cell(0, 7, f"Visa expiry: {visa}    Ticket date: {ticket}", ln=True)
    pdf.ln(4)
    pdf.cell(0, 7, f"Basic: {info['basic_salary']}   Allowances: {info['allowances']}", ln=True)
    pdf.cell(0, 7, f"Present days: {info['present_days']}   Absent days: {info['absent_days']}", ln=True)
    pdf.cell(0, 7, f"Absence deduction: {info['absence_deduction']}", ln=True)
    pdf.cell(0, 7, f"Overtime (raw): {info['overtime_hours_raw']}   Effective: {info['overtime_hours_effective']}", ln=True)
    pdf.cell(0, 7, f"Overtime pay: {info['overtime_pay']}", ln=True)
    pdf.ln(6)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, f"Total Salary: {info['total_salary']}", ln=True)
    pdf.ln(6)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Attendance Details:", ln=True)
    pdf.set_font("Arial", "", 10)
    for rec in att:
        work_date, checkin, checkout, otime = rec
        checkin = checkin or "-"
        checkout = checkout or "-"
        otime = otime or 0
        pdf.cell(0, 6, f"{work_date} | In: {checkin} | Out: {checkout} | OT: {otime}", ln=True)
        if pdf.get_y() > 270:
            pdf.add_page()
    pdf.output(path)

    # record metadata in Firestore optionally
    if firebase_online and db:
        try:
            db.collection("salary_pdfs").add({
                "emp_number": emp_number,
                "file_name": filename,
                "generated_at": datetime.datetime.now().isoformat(),
                "month": m,
                "year": y
            })
        except Exception as e:
            print("Firestore log fail:", e)

    return path

# ---------- Attendance record helpers (offline) ----------
def record_checkin(emp_number):
    now = datetime.datetime.now()
    today = now.date().isoformat()
    shift = "Morning" if 7 <= now.hour < 18 else "Night"
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO attendance (emp_number, checkin, checkout, shift_type, overtime_hours, work_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (emp_number, now.strftime("%Y-%m-%d %H:%M:%S"), None, shift, 0.0, today))
    conn.commit()
    rec_id = cur.lastrowid
    conn.close()
    # optionally push to firestore
    if firebase_online and db:
        try:
            db.collection("attendance").add({
                "emp_number": emp_number,
                "checkin": now.isoformat(),
                "shift_type": shift,
                "work_date": today
            })
        except Exception as e:
            print("Firestore attendance push fail:", e)
    return rec_id

def record_checkout(emp_number):
    now = datetime.datetime.now()
    today = now.date().isoformat()
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, checkin FROM attendance
        WHERE emp_number=? AND work_date=? AND checkout IS NULL
        ORDER BY id DESC LIMIT 1
    """, (emp_number, today))
    r = cur.fetchone()
    if not r:
        conn.close()
        return None
    rec_id, checkin_str = r
    try:
        checkin_dt = datetime.datetime.strptime(checkin_str, "%Y-%m-%d %H:%M:%S")
    except Exception:
        checkin_dt = datetime.datetime.now()
    worked_hours = (now - checkin_dt).total_seconds() / 3600.0
    overtime = max(0.0, worked_hours - 8.0)
    cur.execute("""
        UPDATE attendance SET checkout=?, overtime_hours=? WHERE id=?
    """, (now.strftime("%Y-%m-%d %H:%M:%S"), round(overtime,2), rec_id))
    conn.commit()
    conn.close()
    if firebase_online and db:
        try:
            db.collection("attendance_checkouts").add({
                "emp_number": emp_number,
                "checkout": now.isoformat(),
                "worked_hours": round(worked_hours,2),
                "overtime": round(overtime,2),
                "work_date": today
            })
        except Exception as e:
            print("Firestore checkout push fail:", e)
    return {"worked_hours": round(worked_hours,2), "overtime": round(overtime,2)}

# ---------- Kivy UI (KV string) - تم تعديل جميع الاستدعاءات إلى app.get_text ----------
KV = '''
CustomScreenManager: 
    language: "en"
    is_hr_logged_in: False 
    
    LanguageScreen:
    LoginScreen:
    MainScreen:
    HRScreen:
    AddEmployeeScreen:

<LanguageScreen>:
    name: "language"
    BoxLayout:
        orientation: "vertical"
        padding: 24
        spacing: 16
        Label:
            text: app.get_text('choose_lang') # 🛑 التعديل هنا
            font_size: 22
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: 8
            Button:
                text: app.get_text('english') # 🛑 التعديل هنا
                on_release: root.choose_lang("en")
            Button:
                text: app.get_text('hindi') # 🛑 التعديل هنا
                on_release: root.choose_lang("hi")
            Button:
                text: app.get_text('arabic') # 🛑 التعديل هنا
                on_release: root.choose_lang("ar")

<LoginScreen>:
    name: "login"
    BoxLayout:
        orientation: "vertical"
        padding: 20
        spacing: 12
        Label:
            text: app.get_text('login') # 🛑 التعديل هنا
            font_size: 24
        TextInput:
            id: emp_number
            text: ""
            hint_text: app.get_text('emp_hr_username') # 🛑 التعديل هنا
            multiline: False
        TextInput:
            id: password
            text: ""
            hint_text: app.get_text('password') # 🛑 التعديل هنا
            password: True
            multiline: False
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: 8
            Button:
                text: app.get_text('emp_login') # 🛑 التعديل هنا
                on_release: root.employee_login()
            Button:
                text: app.get_text('hr_login') # 🛑 التعديل هنا
                on_release: root.hr_login()
        Label:
            id: login_status
            text: ""
            markup: True

<MainScreen>:
    name: "main"
    BoxLayout:
        orientation: "vertical"
        padding: 14
        spacing: 8
        Label:
            id: notice_label
            text: ""
            font_size: 14
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: 8
            Button:
                text: app.get_text('check_in') # 🛑 التعديل هنا
                on_release: root.on_checkin()
            Button:
                text: app.get_text('check_out') # 🛑 التعديل هنا
                on_release: root.on_checkout()
        Button:
            text: app.get_text('show_salary') # 🛑 التعديل هنا
            size_hint_y: None
            height: "44dp"
            on_release: root.show_salary()
        Button:
            text: app.get_text('generate_pdf') # 🛑 التعديل هنا
            size_hint_y: None
            height: "44dp"
            on_release: root.generate_pdf()
        Button:
            text: app.get_text('go_hr_panel') # 🛑 التعديل هنا
            size_hint_y: None
            height: "44dp"
            on_release: root.go_hr()
        Button:
            text: app.get_text('logout') # 🛑 التعديل هنا
            size_hint_y: None
            height: "44dp"
            on_release: root.logout()
        Label:
            id: last_action
            text: ""
            font_size: 14

<HRScreen>:
    name: "hr"
    BoxLayout:
        orientation: "vertical"
        padding: 10
        spacing: 8
        Label:
            text: app.get_text('hr_panel') # 🛑 التعديل هنا
            font_size: 18
        ScrollView:
            size_hint_y: 0.5
            GridLayout:
                id: emp_list
                cols: 1
                size_hint_y: None
                height: self.minimum_height
                row_default_height: "48dp"
                row_force_default: True
        BoxLayout:
            orientation: "vertical"
            size_hint_y: 0.45
            spacing: 6
            BoxLayout:
                spacing: 6
                TextInput:
                    id: he_emp_number
                    hint_text: app.get_text('emp_number') # 🛑 التعديل هنا
                TextInput:
                    id: he_name
                    hint_text: app.get_text('name') # 🛑 التعديل هنا
            BoxLayout:
                spacing: 6
                TextInput:
                    id: he_password
                    hint_text: app.get_text('password') # 🛑 التعديل هنا
                    password: True
                TextInput:
                    id: he_basic
                    hint_text: app.get_text('basic_salary') # 🛑 التعديل هنا
            BoxLayout:
                spacing: 6
                TextInput:
                    id: he_allowances
                    hint_text: app.get_text('allowances') # 🛑 التعديل هنا
                TextInput:
                    id: he_visa
                    hint_text: app.get_text('visa_expiry') # 🛑 التعديل هنا
            BoxLayout:
                spacing: 6
                TextInput:
                    id: he_ticket
                    hint_text: app.get_text('ticket_date') # 🛑 التعديل هنا
                Button:
                    text: app.get_text('add_employee_title') # 🛑 التعديل هنا
                    size_hint_x: None
                    width: "140dp"
                    on_release: root.add_employee()
            BoxLayout:
                size_hint_y: None
                height: "44dp"
                spacing: 8
                Button:
                    text: app.get_text('refresh') # 🛑 التعديل هنا
                    on_release: root.refresh_list()
                Button:
                    text: app.get_text('back') # 🛑 التعديل هنا
                    on_release: app.root.current = "main"

<AddEmployeeScreen>:
    name: "add_employee"
    BoxLayout:
        orientation: "vertical"
        padding: 12
        spacing: 8
        Label:
            text: app.get_text('add_employee_title') # 🛑 التعديل هنا
            font_size: 20
        TextInput:
            id: a_emp_number
            hint_text: app.get_text('emp_number') # 🛑 التعديل هنا
            multiline: False
        TextInput:
            id: a_name
            hint_text: app.get_text('name') # 🛑 التعديل هنا
            multiline: False
        TextInput:
            id: a_password
            hint_text: app.get_text('password') # 🛑 التعديل هنا
            password: True
            multiline: False
        TextInput:
            id: a_basic
            hint_text: app.get_text('basic_salary') # 🛑 التعديل هنا
            multiline: False
        TextInput:
            id: a_allowances
            hint_text: app.get_text('allowances') # 🛑 التعديل هنا
            multiline: False
        TextInput:
            id: a_visa
            hint_text: app.get_text('visa_expiry') # 🛑 التعديل هنا
            multiline: False
        TextInput:
            id: a_ticket
            hint_text: app.get_text('ticket_date') # 🛑 التعديل هنا
            multiline: False
        Button:
            text: app.get_text('save') # 🛑 التعديل هنا
            size_hint_y: None
            height: "44dp"
            on_release: root.save_employee()
        Label:
            id: a_status
            text: ""
            markup: True
'''

# ---------- Screen behaviors ----------

class LanguageScreen(Screen):
    def choose_lang(self, lang):
        # الوصول إلى الـ root (وهو CustomScreenManager) وتغيير خاصية اللغة فيه
        App.get_running_app().root.language = lang 
        
        # تغيير اتجاه الكتابة حسب اللغة
        if lang == "ar":
            Window.rtl = True
        else:
            Window.rtl = False
        self.manager.current = "login"

class LoginScreen(Screen):
    # تم تغيير الوصول إلى get_text داخل الدوال
    def employee_login(self):
        app = App.get_running_app()
        emp = self.ids.emp_number.text.strip()
        pw = self.ids.password.text.strip()
        if not emp or not pw:
            self.ids.login_status.text = f"[color=ff0000]{app.get_text('fill_required')}[/color]"
            return
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute("SELECT * FROM employees WHERE emp_number=? AND password=?", (emp, pw))
        user = cur.fetchone()
        conn.close()
        if user:
            # إعادة تعيين حالة المدير عند تسجيل دخول الموظف
            self.manager.is_hr_logged_in = False
            self.manager.current = "main"
            self.manager.get_screen("main").emp_number = emp
            self.ids.login_status.text = ""
        else:
            self.ids.login_status.text = f"[color=ff0000]{app.get_text('login_failed')}[/color]"

    def hr_login(self):
        app = App.get_running_app()
        user = self.ids.emp_number.text.strip()
        pw = self.ids.password.text.strip()
        # اسم المستخدم وكلمة المرور الخاصة بالمدير
        if user == "Mohamed" and pw == "114477":
            # التعديل الأهم لتأمين لوحة المدير: تعيين خاصية is_hr_logged_in
            self.manager.is_hr_logged_in = True
            self.manager.current = "hr"
            self.ids.login_status.text = ""
        else:
            self.ids.login_status.text = f"[color=ff0000]{app.get_text('login_failed')}[/color]"

class MainScreen(Screen):
    emp_number = ""
    def on_pre_enter(self):
        app = App.get_running_app()
        # show notice if day 11
        today = datetime.date.today()
        if today.day == 11:
            self.ids.notice_label.text = app.get_text('monthly_pdf_notice')
        else:
            self.ids.notice_label.text = ""

    def on_checkin(self):
        app = App.get_running_app()
        if not getattr(self, "emp_number", ""):
            self.ids.last_action.text = app.get_text('not_logged_in')
            return
        record_checkin(self.emp_number)
        now = datetime.datetime.now()
        self.ids.last_action.text = f"{app.get_text('check_in')}ed at {now.strftime('%H:%M')}"

    def on_checkout(self):
        app = App.get_running_app()
        if not getattr(self, "emp_number", ""):
            self.ids.last_action.text = app.get_text('not_logged_in')
            return
        res = record_checkout(self.emp_number)
        if not res:
            self.ids.last_action.text = app.get_text('no_checkin')
            return
        self.ids.last_action.text = f"{app.get_text('check_out')}ed. Hours: {res['worked_hours']} OT: {res['overtime']}"

    def show_salary(self):
        app = App.get_running_app()
        if not getattr(self, "emp_number", ""):
            self.ids.last_action.text = app.get_text('not_logged_in')
            return
        info = calculate_salary(self.emp_number)
        if not info:
            self.ids.last_action.text = app.get_text('salary_not_found')
            return
        self.ids.last_action.text = f"Total: {info['total_salary']} | OT pay: {info['overtime_pay']} | Absent: {info['absent_days']}"

    def generate_pdf(self):
        app = App.get_running_app()
        if not getattr(self, "emp_number", ""):
            self.ids.last_action.text = app.get_text('not_logged_in')
            return
        path = generate_salary_pdf(self.emp_number)
        if path:
            self.ids.last_action.text = f"PDF generated: {path}"
        else:
            self.ids.last_action.text = app.get_text('pdf_failed')

    def go_hr(self):
        app = App.get_running_app()
        # التأكد من أن المدير هو المسجل دخوله
        if getattr(self.manager, "is_hr_logged_in", False):
            self.manager.current = "hr"
        else:
            self.ids.last_action.text = f"[color=ff0000]{app.get_text('hr_access_required')}[/color]"

    def logout(self):
        self.emp_number = ""
        # إعادة تعيين حالة المدير عند تسجيل الخروج
        self.manager.is_hr_logged_in = False
        self.manager.current = "login"

class HRScreen(Screen):
    # تم تغيير الوصول إلى get_text داخل الدوال
    def on_enter(self):
        # التأكد مرة أخرى عند الدخول
        if not self.manager.is_hr_logged_in:
            self.manager.current = "login"
            return
        self.refresh_list()

    def refresh_list(self):
        grid = self.ids.emp_list
        grid.clear_widgets()
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute("SELECT emp_number, name, basic_salary, allowances FROM employees ORDER BY emp_number")
        rows = cur.fetchall()
        conn.close()
        for r in rows:
            emp_no, name, basic, allo = r
            row = BoxLayout(size_hint_y=None, height="48dp", spacing=8)
            lbl = Label(text=f"{emp_no} • {name} • B:{basic} A:{allo}", halign="left", valign="middle")
            lbl.bind(size=lbl.setter('text_size'))
            btn = Button(text="Delete", size_hint_x=0.2)
            def make_del(e):
                def _del(inst):
                    self.delete_employee(e)
                return _del
            btn.bind(on_release=make_del(emp_no))
            row.add_widget(lbl)
            row.add_widget(btn)
            grid.add_widget(row)

    def add_employee(self):
        app = App.get_running_app()
        emp_number = self.ids.he_emp_number.text.strip()
        name = self.ids.he_name.text.strip()
        password = self.ids.he_password.text.strip()
        try:
            basic = float(self.ids.he_basic.text.strip() or 0)
        except:
            basic = 0.0
        try:
            allowances = float(self.ids.he_allowances.text.strip() or 0)
        except:
            allowances = 0.0
        visa = self.ids.he_visa.text.strip()
        ticket = self.ids.he_ticket.text.strip()
        
        # استخدام الترجمة في رسائل الخطأ المنبثقة
        if not emp_number or not name or not password:
            popup = Popup(title=app.get_text('error'), 
                          content=Label(text=app.get_text('fill_required')), 
                          size_hint=(0.6,0.4))
            popup.open()
            return
        
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO employees (emp_number, name, password, basic_salary, allowances, visa_expiry, ticket_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (emp_number, name, password, basic, allowances, visa, ticket))
            conn.commit()
            
            if firebase_online and db:
                try:
                    db.collection("employees").document(emp_number).set({
                        "name": name,
                        "basic_salary": basic,
                        "allowances": allowances,
                        "visa_expiry": visa,
                        "ticket_date": ticket
                    })
                except Exception as e:
                    print("Firestore add employee failed:", e)
            
            popup = Popup(title=app.get_text('done'), 
                          content=Label(text=app.get_text('employee_added')), 
                          size_hint=(0.6,0.4))
            popup.open()
            
            # clear fields
            self.ids.he_emp_number.text = ""
            self.ids.he_name.text = ""
            self.ids.he_password.text = ""
            self.ids.he_basic.text = ""
            self.ids.he_allowances.text = ""
            self.ids.he_visa.text = ""
            self.ids.he_ticket.text = ""
            self.refresh_list()
        except sqlite3.IntegrityError:
            popup = Popup(title=app.get_text('error'), 
                          content=Label(text=app.get_text('emp_exists')), 
                          size_hint=(0.6,0.4))
            popup.open()
        finally:
            conn.close()

    def delete_employee(self, emp_number):
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute("DELETE FROM employees WHERE emp_number=?", (emp_number,))
        cur.execute("DELETE FROM attendance WHERE emp_number=?", (emp_number,))
        conn.commit()
        conn.close()
        if firebase_online and db:
            try:
                db.collection("employees").document(emp_number).delete()
            except Exception as e:
                print("Firestore delete failed:", e)
        self.refresh_list()

class AddEmployeeScreen(Screen):
    def save_employee(self):
        app = App.get_running_app()
        emp_number = self.ids.a_emp_number.text.strip()
        name = self.ids.a_name.text.strip()
        password = self.ids.a_password.text.strip()
        try:
            basic = float(self.ids.a_basic.text.strip() or 0)
        except:
            basic = 0.0
        try:
            allowances = float(self.ids.a_allowances.text.strip() or 0)
        except:
            allowances = 0.0
        visa = self.ids.a_visa.text.strip()
        ticket = self.ids.a_ticket.text.strip()
        
        if not emp_number or not name or not password:
            self.ids.a_status.text = f"[color=ff0000]{app.get_text('fill_required')}[/color]"
            return
        
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO employees (emp_number, name, password, basic_salary, allowances, visa_expiry, ticket_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (emp_number, name, password, basic, allowances, visa, ticket))
            conn.commit()
            self.ids.a_status.text = f"[color=00ff00]{app.get_text('saved')}[/color]"
        except sqlite3.IntegrityError:
            self.ids.a_status.text = f"[color=ff0000]{app.get_text('emp_exists')}[/color]"
        finally:
            conn.close()

# ---------- App class ----------
class MuassatyProApp(App):
    # 🌟 إضافة خاصية لغة التطبيق إلى كلاس App مباشرة
    language_manager = ObjectProperty(None)

    def get_text(self, key):
        # الوصول إلى اللغة المختارة من الـ root (CustomScreenManager)
        # إذا كان الـ root (sm) لا يزال None، نستخدم الافتراضي "en"
        lang = getattr(self.root, 'language', 'en')
        return _get_text_func(key, lang)

    def build(self):
        # 1. تحميل ملف KV أولاً
        Builder.load_string(KV)
        
        # 2. إنشاء كائن مدير الشاشات من الكلاس المخصص
        sm = CustomScreenManager()
        
        # 3. إضافة الشاشات إلى المدير
        sm.add_widget( LanguageScreen(name="language") )
        sm.add_widget( LoginScreen(name="login") )
        sm.add_widget( MainScreen(name="main") )
        sm.add_widget( HRScreen(name="hr") )
        sm.add_widget( AddEmployeeScreen(name="add_employee") )
        
        # 4. تعيين الجذر
        self.root = sm
        
        # schedule hourly check for day 11 to generate PDFs once
        Clock.schedule_interval(self.check_monthly_pdfs, 60*60)
        return sm

    def check_monthly_pdfs(self, dt):
        today = datetime.date.today()
        if today.day != 11:
            return
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        # check notifications table to see if already ran today
        cur.execute("SELECT * FROM notifications WHERE key=? AND created_at LIKE ?", ("monthly_pdf_generated", f"{today.isoformat()}%"))
        if cur.fetchone():
            conn.close()
            return
        # generate for all employees
        cur.execute("SELECT emp_number FROM employees")
        rows = cur.fetchall()
        for r in rows:
            emp = r[0]
            try:
                path = generate_salary_pdf(emp)
                print("Generated PDF:", path)
            except Exception as e:
                print("PDF generation error for", emp, e)
        # insert notification record
        cur.execute("INSERT INTO notifications (key, message, created_at) VALUES (?, ?, ?)",
                    ("monthly_pdf_generated", f"PDFs generated for {today.isoformat()}", datetime.datetime.now().isoformat()))
        conn.commit()
        conn.close()

if __name__ == "__main__":
    MuassatyProApp().run()
