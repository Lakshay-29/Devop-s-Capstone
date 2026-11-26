from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from sqlalchemy.exc import IntegrityError
from app import db
from app.models import Student

main = Blueprint("main", __name__)

@main.get("/")
def index():
    students = Student.query.order_by(Student.id.desc()).all()
    return render_template("index.html", students=students)

@main.post("/students")
def add_student():
    student = Student(
        name=request.form.get("name", "").strip(),
        email=request.form.get("email", "").strip().lower(),
        course=request.form.get("course", "").strip(),
        year=int(request.form.get("year", "1"))
    )
    if not all([student.name, student.email, student.course]) or student.year < 1:
        flash("Please provide valid student details.", "error")
        return redirect(url_for("main.index"))
    db.session.add(student)
    try:
        db.session.commit()
        flash("Student added successfully.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("That email address is already registered.", "error")
    return redirect(url_for("main.index"))

@main.post("/students/<int:student_id>/delete")
def delete_student(student_id):
    student = db.get_or_404(Student, student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.", "success")
    return redirect(url_for("main.index"))

@main.get("/health")
def health():
    return jsonify(status="healthy"), 200

@main.get("/api/students")
def students_api():
    students = Student.query.order_by(Student.id).all()
    return jsonify([{"id": s.id, "name": s.name, "email": s.email,
                     "course": s.course, "year": s.year} for s in students])
