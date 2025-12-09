
from flask import Flask, render_template, request, redirect, url_for, session, flash
from Models import db, Users, Doctor, Patient,PatientHistory, Appointment

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///hospital_simple.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "change-this"

db.init_app(app)

# create tables and default admin once, when app starts
with app.app_context():
    db.create_all()
    admin = Users.query.filter_by(role="admin").first()
    if not admin:
        admin = Users(username="admin", password="admin", role="admin")
        db.session.add(admin)
        db.session.commit()



@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        confirm = request.form["confirm password"]
        role = request.form["role"].strip().lower()   # use selected role

        if password != confirm:
            flash("Password do not match")
            return redirect(url_for("register"))

        if Users.query.filter_by(username=username).first():
            flash("Username already exists")
            return redirect(url_for("register"))

        user = Users(username=username, password=password, role=role)
        db.session.add(user)
        db.session.flush()

        if role == "patient":
            patient = Patient(name=username)
            db.session.add(patient)

        db.session.commit()

        flash("Registered. Please login.")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")  # name in your login form
        password = request.form["password"]

        user = Users.query.filter_by(username=username, password=password).first()
        if not user:
            flash("Invalid credentials")
            return redirect(url_for("login"))

        session["user_id"] = user.username
        session["role"] = user.role

        if user.role == "admin":
            return redirect(url_for("admin_dashboard"))
        elif user.role == "doctor":
            return redirect(url_for("doctors_dashboard"))
        else:
            return redirect(url_for("Patient_Dashboard"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

from flask import session

def current_user():
    username = session.get("user_id")
    print("CURRENT USER FROM SESSION:", username)
    if not username:
        return None
    return Users.query.filter_by(username=username).first()

@app.route("/admin")
def admin_dashboard():
    user = current_user()
    if not user or user.role != "admin":
        return redirect(url_for("login"))

    doctors = Doctor.query.all()
    patients = Patient.query.all()
    appointments = Appointment.query.all()
    return render_template(
        "admin_dashboard.html",
        user=user,
        doctors=doctors,
        patients=patients,
        appointments=appointments,
    )

@app.route("/admin/add_doctor", methods=["GET", "POST"])
def add_doctor():
    user = current_user()
    if not user or user.role != "admin":
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        dept = request.form["department"]
        doctor = Doctor(name=name, department=dept)
        db.session.add(doctor)
        db.session.commit()
        return redirect(url_for("admin_dashboard"))

    return render_template("New_doctor_register.html")


@app.route("/patient_history")
def Patient_history():
    histories = PatientHistory.query.order_by(PatientHistory.visit_date.desc()).all()
    return render_template("Patient_history.html", histories=histories)



@app.route("/doctor")
def doctors_dashboard():
    user = current_user()
    if not user or user.role != "doctor":
        return redirect(url_for("login"))

    doctor = Doctor.query.filter_by(name=user.username).first()
    if doctor:
        appts = Appointment.query.filter_by(doctor_id=doctor.id).all()
    else:
        appts = []
    return render_template("doctors_dashboard.html", user=user, appointments=appts)


@app.route("/patient")
def Patient_Dashboard():
    user = current_user()
    if not user or user.role != "patient":
        return redirect(url_for("login"))

    patient = Patient.query.filter_by(name=user.username).first()
    if patient:
        appts = Appointment.query.filter_by(patient_id=patient.id).all()
    else:
        appts = []
    return render_template("Patient_Dashboard.html", user=user, appointments=appts)


if __name__ == "__main__":
    app.run(debug=True)