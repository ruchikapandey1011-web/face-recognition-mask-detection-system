import cv2
import mysql.connector
import pyttsx3
import os

from datetime import datetime

from utils.recognition import recognize_face
from utils.mask_detector import detect_mask

# Create screenshots directory if not exists

os.makedirs(
    "static/screenshots",
    exist_ok=True
)

# Initialize voice engine

engine = pyttsx3.init()

# MySQL Connection

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="face_detection_system"
)

cursor = connection.cursor()

# Webcam Initialization

cam = cv2.VideoCapture(0)

cam.set(3, 640)
cam.set(4, 480)

while True:

    ret, frame = cam.read()

    if not ret:
        break

    # Resize frame for faster processing

    small_frame = cv2.resize(
        frame,
        (0, 0),
        fx=0.5,
        fy=0.5
    )

    # Face Recognition

    boxes, names = recognize_face(
        small_frame
    )

    for ((top, right, bottom, left), name) in zip(
        boxes,
        names
    ):

        # Scale coordinates back

        top *= 2
        right *= 2
        bottom *= 2
        left *= 2

        # Extract face

        face = frame[
            top:bottom,
            left:right
        ]

        # Skip invalid face regions

        if face.shape[0] < 80 or face.shape[1] < 80:
            continue

        # Improve low-light visibility

        face = cv2.convertScaleAbs(
            face,
            alpha=1.3,
            beta=40
        )

        # Reduce blur

        face = cv2.GaussianBlur(
            face,
            (3, 3),
            0
        )

        # Mask detection

        try:

            mask_status = detect_mask(face)

        except:

            mask_status = "Unknown"

        # Default rectangle color

        color = (0, 255, 0)

        # Brightness detection

        gray_face = cv2.cvtColor(
            face,
            cv2.COLOR_BGR2GRAY
        )

        brightness = gray_face.mean()

        # Low light handling

        if brightness < 60:

            mask_status = "Low Light"

            color = (0, 165, 255)

        # No mask detected

        elif mask_status == "No Mask":

            color = (0, 0, 255)

            engine.say(
                "Please wear mask"
            )

            engine.runAndWait()

        # Mask detected

        elif mask_status == "Mask":

            color = (0, 255, 0)

        # Draw rectangle

        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            color,
            2
        )

        # Display text

        text = f"{name} - {mask_status}"

        cv2.putText(
            frame,
            text,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )

        # Unknown person alert system

        if name == "Unknown":

            screenshot_path = (
                f"static/screenshots/"
                f"{datetime.now().timestamp()}.jpg"
            )

            # Save screenshot

            cv2.imwrite(
                screenshot_path,
                frame
            )

            # Prevent duplicate unknown alerts

            cursor.execute(
                '''
                SELECT *
                FROM unknown_alerts
                WHERE TIMESTAMPDIFF(
                    SECOND,
                    detected_at,
                    NOW()
                ) < 30
                '''
            )

            existing_alert = cursor.fetchone()

            if not existing_alert:

                # Save alert in database

                cursor.execute(
                    '''
                    INSERT INTO unknown_alerts(
                        image_path
                    )
                    VALUES(%s)
                    ''',
                    (screenshot_path,)
                )

                connection.commit()

                # Voice alert

                engine.say(
                    "Warning. Unknown person detected"
                )

                engine.runAndWait()

            # Red warning message

            cv2.putText(
                frame,
                "ALERT : UNKNOWN PERSON DETECTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                3
            )

        # Prevent duplicate attendance logs

        cursor.execute(
            '''
            SELECT *
            FROM attendance_logs
            WHERE person_name = %s
            AND TIMESTAMPDIFF(
                SECOND,
                created_at,
                NOW()
            ) < 30
            ''',
            (name,)
        )

        existing_log = cursor.fetchone()

        if not existing_log:

            cursor.execute(
                '''
                INSERT INTO attendance_logs(
                    person_name,
                    mask_status
                )
                VALUES(%s,%s)
                ''',
                (name, mask_status)
            )

            connection.commit()

    # Auto delete attendance logs older than 10 minutes

    cursor.execute(
        '''
        DELETE FROM attendance_logs
        WHERE created_at <
        NOW() - INTERVAL 10 MINUTE
        '''
    )

    connection.commit()

    # Display webcam window

    cv2.imshow(
        "Face Recognition + Mask Detection",
        frame
    )

    # Exit on pressing Q

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup

cam.release()

cv2.destroyAllWindows()

cursor.close()

connection.close()