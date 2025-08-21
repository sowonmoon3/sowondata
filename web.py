from flask import Flask, render_template, request, redirect, url_for, session # type: ignore
import sqlite3, datetime

app = Flask(__name__)
app.secret_key = "ansthdnjs"   # 세션을 위한 비밀키 (아무 문자열로 바꿔주세요)
DB_FILE = "health.db"

# DB 연결 헬퍼
def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# 로그인 페이지
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_id = request.form["id"]
        password = request.form["password"]

        conn = get_db_connection()
        doctor = conn.execute(
            "SELECT * FROM doctors WHERE id=? AND password=?",
            (user_id, password)
        ).fetchone()
        conn.close()

        if doctor:
            session["user"] = doctor["name"]   # 로그인 성공 시 이름 저장
            return redirect(url_for("index"))
        else:
            return render_template("login.html", error="아이디 또는 비밀번호가 올바르지 않습니다.")

    return render_template("login.html")

# 로그아웃
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# 메인 페이지 + 검색 (로그인 필요)
@app.route("/", methods=["GET", "POST"])
def index():
    if "user" not in session:
        return redirect(url_for("login"))

    username = session["user"]
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    patients = []
    if request.method == "POST":
        name_keyword = request.form["name"]
        age_keyword = request.form["age"]

        conn = get_db_connection()
        patients = conn.execute("""
            SELECT * FROM healthdata
            WHERE name LIKE ? AND age = ?
        """, (f"%{name_keyword}%", age_keyword)).fetchall()
        conn.close()

    return render_template("index.html", patients=patients, username=username, now=now)

# 전체 환자 목록
@app.route("/list")
def list_patients():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    patients = conn.execute("SELECT * FROM healthdata").fetchall()
    conn.close()
    return render_template("list.html", patients=patients)

# 환자 추가
@app.route("/add", methods=["GET", "POST"])
def add_patient():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        data = [request.form[field] for field in [
            "name", "age", "gender", "Blood_Type", "Medical_Condition",
            "Date_of_Admission", "Doctor", "Hospital", "Insurance_Provider",
            "Billing_Amount", "Room_Number", "Admission_Type", "Discharge_Date",
            "Medication", "Test_Results"
        ]]
        conn = get_db_connection()
        conn.execute("""
            INSERT INTO healthdata (
                name, age, gender, Blood_Type, Medical_Condition,
                Date_of_Admission, Doctor, Hospital, Insurance_Provider,
                Billing_Amount, Room_Number, Admission_Type, Discharge_Date,
                Medication, Test_Results
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)
        conn.commit()
        conn.close()
        return redirect(url_for("list_patients"))
    return render_template("add.html")

# 환자 수정
@app.route("/edit/<name>/<date>", methods=["GET", "POST"])
def edit_patient(name, date):
    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    patient = conn.execute("""
        SELECT * FROM healthdata
        WHERE name = ? AND Date_of_Admission = ?
    """, (name, date)).fetchone()

    if request.method == "POST":
        data = [request.form[field] for field in [
            "age", "gender", "Blood_Type", "Medical_Condition",
            "Date_of_Admission", "Doctor", "Hospital", "Insurance_Provider",
            "Billing_Amount", "Room_Number", "Admission_Type", "Discharge_Date",
            "Medication", "Test_Results"
        ]]
        conn.execute("""
            UPDATE healthdata
            SET age=?, gender=?, Blood_Type=?, Medical_Condition=?,
                Date_of_Admission=?, Doctor=?, Hospital=?, Insurance_Provider=?,
                Billing_Amount=?, Room_Number=?, Admission_Type=?, Discharge_Date=?,
                Medication=?, Test_Results=?
            WHERE name=? AND Date_of_Admission=?
        """, data + [name, date])
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    conn.close()
    return render_template("edit.html", patient=patient)

if __name__ == "__main__":
    app.run('0.0.0.0', port=5000, debug=True)