# SMART MOTOR CONDITION MONITORING SYSTEM
## Final Project Report

**Institution:** Tumba College  
**Programme:** Mechanical Engineering – Mechatronics Technology  
**Course:** GENAI801 – Artificial Intelligence for Mechatronics  
**Project:** Smart Motor Condition Monitoring System

### 1. Introduction

This project developed an educational condition-monitoring prototype that measures temperature and vibration and uses machine learning to classify the monitored condition as STABLE or DISTURBED.

The system integrates an ESP8266 NodeMCU, DS18B20 temperature sensor, SW-420 vibration sensor, Python, MySQL, and a Streamlit dashboard.

### 2. System Implementation

The DS18B20 measures temperature, while the SW-420 detects vibration events. The ESP8266 sends readings to a Python application through USB serial communication at approximately two-second intervals.

Python stores the sensor readings in a MySQL database. The Streamlit dashboard displays live monitoring information, reading history, system status, and AI predictions.

The database contains four main tables: devices, sensors, sessions, and readings.

### 3. Experimental Dataset

Twelve separate experimental sessions were collected:

- 6 STABLE sessions.
- 6 DISTURBED sessions.

The prepared dataset contains 370 samples:
- STABLE: 184 samples.
- DISTURBED: 186 samples.

The disturbed condition was demonstrated through controlled tapping on a safe tabletop test setup.

### 4. Machine Learning and Evaluation

Logistic Regression and Decision Tree classifiers were compared using a preprocessing pipeline where required.

The dataset was split by complete session:

| Dataset split | Sessions | Samples |
|---|---:|---:|
| Training | 8 | 246 |
| Validation | 2 | 62 |
| Final testing | 2 | 62 |

Decision Tree achieved better validation performance and was selected.

**Validation results:**

| Metric | Logistic Regression | Decision Tree |
|---|---:|---:|
| Accuracy | 87.10% | 98.39% |
| Precision | 100% | 100% |
| Recall | 74.19% | 96.77% |
| F1-score | 85.19% | 98.36% |

**Final test results for the selected Decision Tree:**

- Accuracy: 100%
- Precision: 100%
- Recall: 100%
- F1-score: 100%

Confusion matrix, with class order STABLE and DISTURBED:

`[[31, 0], [0, 31]]`

The selected model was saved as `models/selected_model.joblib` and successfully loaded for prediction.

### 5. Important Experimental Considerations

The collected data showed a substantial temperature difference between STABLE and DISTURBED sessions. To reduce the risk of the classifier learning temperature differences instead of vibration behaviour, the AI model uses vibration count as its classification feature.

Temperature is still measured and displayed by the monitoring system.

The SW-420 provides digital trigger counts over each two-second sampling window; it does not measure calibrated vibration amplitude.

### 6. Conclusion

The project successfully demonstrates the integration of embedded sensors, serial communication, MySQL database storage, data visualization, and machine learning.

The prototype collects and stores sensor readings, displays monitoring information, and predicts STABLE or DISTURBED conditions using the selected Decision Tree model.

### 7. Limitations and Future Improvements

The prototype is an educational tabletop demonstration and not a certified industrial motor fault-diagnosis system. The final test result represents only two held-out experimental sessions and should not be generalized to industrial machines.

Future improvements could include collecting more sessions under varied conditions, calibrating vibration measurements, and testing the system on an approved motor test rig.

**Hardware note:** The implemented prototype uses an ESP8266 NodeMCU. This should be confirmed with the lecturer if the project specification requires an ESP32.