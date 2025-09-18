from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message

app = Flask(__name__)
app.secret_key = "supersecret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
db = SQLAlchemy(app)

app.config['MAIL_SERVER'] = 'sandbox.smtp.mailtrap.io'
app.config['MAIL_PORT'] = 2525
app.config['MAIL_USERNAME'] = "51648e062e59c2"  
app.config['MAIL_PASSWORD'] = "****4110"     
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False

mail = Mail(app)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    phone = db.Column(db.String(15))
    course = db.Column(db.String(50))
    status = db.Column(db.String(20), default="Pending")

@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        course = request.form['course']

        if not name or not email or not phone:
            flash("All fields are required!", "danger")
            return redirect(url_for("register"))
        if not phone.isdigit() or len(phone) != 10:
            flash("Phone must be 10 digits", "danger")
            return redirect(url_for("register"))
        
        student = Student(name=name, email=email, phone=phone, course=course)
        db.session.add(student)
        db.session.commit()
        flash("Registration submitted successfully!", "success")
        return redirect(url_for("register"))
    return render_template("register.html")

@app.route("/admin")
def admin():
    students = Student.query.all()
    return render_template("admin.html", students=students)

@app.route("/approve/<int:id>")
def approve(id):
    student = Student.query.get(id)
    student.status = "Approved"
    db.session.commit()

    msg = Message("Admission Approved",
                  sender="your_email@gmail.com",
                  recipients=[student.email])
    msg.body = f"Dear {student.name}, your admission is approved for {student.course}."
    mail.send(msg)

    flash(f"Approved {student.name} and email sent!", "success")
    return redirect(url_for("admin"))

@app.route("/reject/<int:id>")
def reject(id):
    student = Student.query.get(id)
    student.status = "Rejected"
    db.session.commit()

    flash(f"Rejected {student.name}", "danger")
    return redirect(url_for("admin"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
