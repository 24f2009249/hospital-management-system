from flask import Flask,render_template
import sqlite3
import os.path
from flask_sqlalchemy import SQLAlchemy
from datetime import date
db = SQLAlchemy()  

class Users(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    fullname = db.Column(db.String, nullable=True)
    role = db.Column(db.String(10), nullable=False)

class Admin(db.Model):
    __tablename__="admin"
    id = db.Column(db.Integer,primary_key = True)
    username = db.Column(db.String(100),nullable = False)
    password = db.Column(db.String(100),nullable = False)
    

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    department = db.Column(db.String(40), nullable=False)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)


class PatientHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    visit_date = db.Column(db.Date, nullable=False, default=date.today)
    notes = db.Column(db.Text)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"), nullable=False)
    date = db.Column(db.String(20), nullable=False)   # e.g. "24/09/2025"
    time = db.Column(db.String(20), nullable=False)   # e.g. "08 am - 12 pm"
    status = db.Column(db.String(20), default="scheduled")
