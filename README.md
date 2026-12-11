# Smart Motor Condition Monitoring System

## 1. Project Overview

This project presents an educational Smart Motor Condition Monitoring prototype. It monitors temperature and vibration using an ESP8266 NodeMCU, a DS18B20 temperature sensor, and an SW-420 vibration sensor.

Sensor readings are transmitted to a Python application through USB serial communication and stored in a MySQL database. A Streamlit dashboard displays live readings, historical data, and AI-based condition predictions.

The AI system classifies the monitored condition as **STABLE** or **DISTURBED**.

**Important:** This is an educational tabletop prototype, not a certified industrial motor fault-diagnosis system.

## 2. Hardware Components

- ESP8266 NodeMCU
- DS18B20 temperature sensor
- SW-420 vibration sensor
- 4.7 kΩ resistor
- Breadboard and jumper wires
- USB cable
- Computer

## 3. Software and Technologies

- Arduino IDE
- Python
- Visual Studio Code
- MySQL and phpMyAdmin
- Streamlit
- Pandas and NumPy
- Scikit-learn
- Joblib
- PySerial
- Altair

## 4. System Architecture

ESP8266 NodeMCU → USB Serial Communication → Python Application → MySQL Database → Streamlit Dashboard → AI Prediction

## 5. Database

Database name: `smart_motor_monitoring`

Main tables:
- `devices`
- `sensors`
- `sessions`
- `readings`

The database stores sensor readings, timestamps, session information, and data quality status.

The SQL backup is located in:

`database/smart_motor_monitoring_final_backup.sql`

## 6. Dataset

The experimental dataset contains 370 samples from 12 separately recorded sessions:

- 6 STABLE sessions
- 6 DISTURBED sessions

Class distribution:
- STABLE: 184 samples
- DISTURBED: 186 samples

The SW-420 sensor records digital vibration trigger counts over each two-second sampling window.

## 7. Artificial Intelligence

Two classification models were compared:

- Logistic Regression
- Decision Tree

The dataset was split by complete session:

- Training: 8 sessions
- Validation: 2 sessions
- Final testing: 2 untouched sessions

The Decision Tree model was selected using validation performance.

Final test results:
- Accuracy: 100%
- Precision: 100%
- Recall: 100%
- F1-score: 100%

Confusion matrix (STABLE, DISTURBED):

`[[31, 0], [0, 31]]`

The selected trained pipeline is stored at:

`models/selected_model.joblib`

The AI classifier uses vibration count as its input feature. Temperature is monitored separately because the collected experimental data showed a temperature difference between the STABLE and DISTURBED sessions.

These results apply to the collected experimental dataset and should not be interpreted as proof of industrial performance.

## 8. Running the Project

1. Start Apache and MySQL using XAMPP.
2. Confirm that the `smart_motor_monitoring` database exists.
3. Connect the ESP8266 NodeMCU and close the Arduino Serial Monitor.
4. Confirm the configured serial port in `dashboard/app.py` (currently COM8).
5. Activate the project's Python virtual environment.
6. Install dependencies if required:

`pip install -r requirements.txt`

7. Start the dashboard:

`streamlit run dashboard/app.py`

8. Open the local dashboard address displayed by Streamlit.

## 9. Project Limitations

- This is a tabletop educational prototype.
- The SW-420 provides digital trigger counts, not calibrated vibration amplitude.
- The AI classifier uses vibration count only.
- The final test covers two held-out experimental sessions.
- The prototype is not intended for industrial safety or certified fault diagnosis.

## 10. Project Files

- `arduino/` – ESP8266 firmware
- `backend/` – Python backend code
- `dashboard/` – Streamlit dashboard
- `database/` – MySQL database backup
- `models/` – Saved AI model
- `notebooks/` – Data collection and AI training notebooks
- `reports/` – Evaluation metrics and project report
- `requirements.txt` – Python dependencies

## 11. Conclusion

The project demonstrates the integration of embedded sensors, serial communication, database storage, dashboard visualization, and machine learning for educational condition monitoring.