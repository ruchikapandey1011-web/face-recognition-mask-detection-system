from flask import Flask, render_template
import mysql.connector

app = Flask(__name__)

# MySQL Connection

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="face_detection_system"
)

cursor = connection.cursor(
    dictionary=True
)

# Dashboard Route

@app.route('/')
def dashboard():

    # Fetch attendance logs

    cursor.execute(
        '''
        SELECT *
        FROM attendance_logs
        ORDER BY created_at DESC
        '''
    )

    logs = cursor.fetchall()

    # Fetch users

    cursor.execute(
        '''
        SELECT *
        FROM users
        '''
    )

    users = cursor.fetchall()

    # Fetch unknown alerts

    cursor.execute(
        '''
        SELECT *
        FROM unknown_alerts
        ORDER BY detected_at DESC
        '''
    )

    alerts = cursor.fetchall()

    # Statistics

    total_logs = len(logs)

    total_users = len(users)

    total_alerts = len(alerts)

    total_mask = len([
        log for log in logs
        if log['mask_status'] == 'Mask'
    ])

    total_no_mask = len([
        log for log in logs
        if log['mask_status'] == 'No Mask'
    ])

    return render_template(
        'index.html',

        logs=logs,

        total_logs=total_logs,

        total_users=total_users,

        total_alerts=total_alerts,

        total_mask=total_mask,

        total_no_mask=total_no_mask
    )

# Users Page

@app.route('/users')
def users():

    cursor.execute(
        '''
        SELECT *
        FROM users
        ORDER BY id DESC
        '''
    )

    users = cursor.fetchall()

    return render_template(
        'users.html',
        users=users
    )

# Attendance Page

@app.route('/attendance')
def attendance():

    cursor.execute(
        '''
        SELECT *
        FROM attendance_logs
        ORDER BY created_at DESC
        '''
    )

    logs = cursor.fetchall()

    return render_template(
        'attendance.html',
        logs=logs
    )

# Unknown Alerts Page

@app.route('/alerts')
def alerts():

    cursor.execute(
        '''
        SELECT *
        FROM unknown_alerts
        ORDER BY detected_at DESC
        '''
    )

    alerts = cursor.fetchall()

    return render_template(
        'alerts.html',
        alerts=alerts
    )

# Run Flask App

if __name__ == '__main__':

    app.run(
        debug=True
    )