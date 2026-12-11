
import streamlit as st
import pandas as pd
import mysql.connector
import serial
import joblib
import time
import altair as alt

from pathlib import Path
from datetime import datetime, timezone


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = PROJECT_ROOT / "models" / "selected_model.joblib"

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "motor_app",
    "password": "",
    "database": "smart_motor_monitoring"
}

SERIAL_PORT = "COM8"
BAUD_RATE = 115200


# =====================================================
# 2. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Smart Motor Monitoring",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 3. PROFESSIONAL DARK THEME
# =====================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #0b1220 0%,
        #101c30 50%,
        #14263d 100%
    );
    color: #eaf2ff;
}

/* Main content spacing */
.block-container {
    padding-top: 3rem;
    padding-bottom: 2rem;
}

/* Streamlit header */
header[data-testid="stHeader"] {
    background: rgba(11, 18, 32, 0.95);
}

/* Main headings */
h1, h2, h3, h4 {
    color: #f1f6ff !important;
    font-weight: 700 !important;
}

/* Normal text */
p, label, li {
    color: #d1deef;
}

/* Main dashboard title */
.main-title {
    color: #ffffff;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: 0.3px;
    margin-bottom: 8px;
}

/* Subtitle */
.subtitle {
    color: #9bb4d0;
    font-size: 15px;
    margin-bottom: 18px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #080f1c;
    border-right: 1px solid #263b56;
}

section[data-testid="stSidebar"] * {
    color: #e4efff;
}

/* Sidebar navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 8px;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #1b2c43,
        #17263a
    );
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #304965;
    box-shadow: 0 5px 18px rgba(0,0,0,0.25);
}

/* Metric labels */
div[data-testid="stMetricLabel"] {
    color: #a9bfd8 !important;
    font-size: 14px;
}

/* Metric values */
div[data-testid="stMetricValue"] {
    color: #42ddc0 !important;
    font-size: 28px;
    font-weight: 800;
}

/* Metric delta */
div[data-testid="stMetricDelta"] {
    color: #9bb4d0 !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(
        90deg,
        #087f8c,
        #079b9b
    );
    color: #ffffff !important;
    border: 1px solid #16b6ae;
    border-radius: 10px;
    min-height: 45px;
    font-weight: 700;
    transition: 0.2s ease;
}

/* Button hover */
.stButton > button:hover {
    background: #10a9a4;
    border-color: #55e5d5;
    color: #ffffff !important;
}

/* Download button */
.stDownloadButton > button {
    background: #203b58;
    color: #ffffff !important;
    border: 1px solid #3b6488;
    border-radius: 9px;
}

/* Download button hover */
.stDownloadButton > button:hover {
    background: #285477;
    color: #ffffff !important;
}

/* Data tables */
div[data-testid="stDataFrame"] {
    background: #17263a;
    border: 1px solid #304965;
    border-radius: 12px;
    overflow: hidden;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background: #17263a !important;
    color: #ffffff !important;
    border: 1px solid #39536f !important;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] {
    background: #17263a;
    color: #ffffff;
}

/* Dividers */
hr {
    border-color: #304965 !important;
}

/* Captions */
.stCaption,
small {
    color: #9bb4d0 !important;
}

/* Links */
a {
    color: #42ddc0 !important;
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Code blocks */
.stCodeBlock {
    border: 1px solid #304965;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. LOAD AI MODEL
# =====================================================

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


try:
    model = load_model()
    model_available = True

except Exception as error:
    model = None
    model_available = False


# =====================================================
# 5. MYSQL CONNECTION
# =====================================================

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# =====================================================
# 6. KEEP ESP8266 SERIAL CONNECTION OPEN
# =====================================================

@st.cache_resource
def get_serial_connection():

    esp = serial.Serial(
        port=SERIAL_PORT,
        baudrate=BAUD_RATE,
        timeout=0.2
    )

    # The ESP8266 may restart when COM8 opens.
    time.sleep(2)

    esp.reset_input_buffer()

    return esp


def read_esp_sample():

    try:

        esp = get_serial_connection()

        if not esp.is_open:
            raise serial.SerialException(
                "Serial connection is closed."
            )

        latest_sample = None

        # Read all currently available serial lines.
        while esp.in_waiting > 0:

            line = esp.readline().decode(
                "utf-8",
                errors="ignore"
            ).strip()

            if not line:
                continue

            parts = line.split(",")

            if len(parts) != 3:
                continue

            try:

                device_time = int(parts[0])
                temperature = float(parts[1])
                vibration = int(parts[2])

            except ValueError:
                continue

            if not (-40 <= temperature <= 125):
                continue

            if vibration < 0:
                continue

            latest_sample = (
                temperature,
                vibration
            )

        return latest_sample

    except serial.SerialException:

        # Clear the cached connection so it can reconnect.
        get_serial_connection.clear()

        raise


# =====================================================
# 7. SAVE SENSOR READINGS TO MYSQL
# =====================================================

def save_readings(temperature, vibration):

    connection = None
    cursor = None

    recorded_at = datetime.now(
        timezone.utc
    ).replace(
        tzinfo=None,
        microsecond=0
    )

    sql = """
    INSERT INTO readings
    (
        sensor_id,
        session_id,
        reading_value,
        recorded_at_utc,
        quality_status
    )
    VALUES (%s, NULL, %s, %s, 'VALID')
    """

    values = [
        (1, temperature, recorded_at),
        (2, vibration, recorded_at)
    ]

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.executemany(sql, values)

        connection.commit()

    except Exception:

        if connection:
            connection.rollback()

        raise

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =====================================================
# 8. GET RECENT SENSOR HISTORY
# =====================================================

def get_history():

    connection = None

    query = """
    SELECT
        recorded_at_utc,

        MAX(
            CASE
                WHEN sensor_id = 1
                THEN reading_value
            END
        ) AS temperature_c,

        MAX(
            CASE
                WHEN sensor_id = 2
                THEN reading_value
            END
        ) AS vibration_count

    FROM readings

    WHERE sensor_id IN (1, 2)
      AND quality_status = 'VALID'

    GROUP BY recorded_at_utc

    ORDER BY recorded_at_utc DESC

    LIMIT 100
    """

    try:

        connection = get_connection()

        data = pd.read_sql(
            query,
            connection
        )

    finally:

        if connection:
            connection.close()

    if not data.empty:

        data["recorded_at_utc"] = pd.to_datetime(
            data["recorded_at_utc"]
        )

        # Only display complete temperature/vibration pairs.
        data = data.dropna(
            subset=[
                "temperature_c",
                "vibration_count"
            ]
        )

        data["vibration_count"] = (
            data["vibration_count"].astype(int)
        )

        data = data.sort_values(
            "recorded_at_utc"
        ).reset_index(drop=True)

    return data


# =====================================================
# 9. CREATE DARK ALTAIR CHART
# =====================================================

def create_dark_chart(
    data,
    x_column,
    y_column,
    y_title,
    line_color
):

    chart = (
        alt.Chart(data)

        .mark_line(
            point=alt.OverlayMarkDef(
                filled=True,
                color=line_color,
                size=45
            ),
            color=line_color,
            strokeWidth=3
        )

        .encode(

            x=alt.X(
                f"{x_column}:T",
                title="Recorded Time",
                axis=alt.Axis(
                    labelColor="#d1deef",
                    titleColor="#d1deef",
                    gridColor="#304965",
                    domainColor="#58718d",
                    tickColor="#58718d",
                    labelAngle=-30
                )
            ),

            y=alt.Y(
                f"{y_column}:Q",
                title=y_title,
                axis=alt.Axis(
                    labelColor="#d1deef",
                    titleColor="#d1deef",
                    gridColor="#304965",
                    domainColor="#58718d",
                    tickColor="#58718d"
                )
            ),

            tooltip=[
                alt.Tooltip(
                    f"{x_column}:T",
                    title="Recorded Time",
                    format="%Y-%m-%d %H:%M:%S"
                ),

                alt.Tooltip(
                    f"{y_column}:Q",
                    title=y_title,
                    format=".2f"
                )
            ]
        )

        .properties(
            height=300,
            background="#17263a"
        )

        .configure_view(
            stroke="#304965"
        )

        .configure_axis(
            grid=True
        )

        .configure(
            background="#17263a"
        )
    )

    return chart.interactive()


# =====================================================
# 10. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown(
    """
<div style="text-align:center; padding:15px 5px;">
    <div style="font-size:38px;">⚙️</div>
    <div style="font-size:20px; font-weight:800; color:#42ddc0;">
        SMART MOTOR
    </div>
    <div style="font-size:12px; color:#9bb4d0;">
        CONDITION MONITORING
    </div>
</div>
""",
    unsafe_allow_html=True,
)

st.sidebar.divider()

page = st.sidebar.radio(
    "DASHBOARD MENU",
    [
        "Overview",
        "Sensor Monitoring",
        "Reading History",
        "AI Information"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### Hardware")

st.sidebar.write("🖥️ ESP8266 NodeMCU")
st.sidebar.write("🌡️ DS18B20 Temperature")
st.sidebar.write("📳 SW-420 Vibration")

st.sidebar.divider()

st.sidebar.markdown("### Software")

st.sidebar.write("🗄️ MySQL Database")
st.sidebar.write("🤖 Decision Tree AI")

st.sidebar.divider()

st.sidebar.caption(
    "Educational Mechatronics Project"
)


# =====================================================
# 11. DASHBOARD HEADER
# =====================================================

st.markdown(
    """
    <div class="main-title">
        ⚙️ Smart Motor Condition Monitoring
    </div>

    <div class="subtitle">
        Intelligent temperature, vibration and machine
        learning monitoring system
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()


# =====================================================
# 12. AUTOMATIC LIVE MONITORING
# =====================================================

@st.fragment(run_every="2s")
def live_dashboard():

    # -----------------------------------------------
    # A. AUTOMATICALLY READ ESP8266
    # -----------------------------------------------

    if "serial_status" not in st.session_state:
        st.session_state["serial_status"] = "STARTING"

    if "last_update" not in st.session_state:
        st.session_state["last_update"] = "Waiting..."

    if "last_error" not in st.session_state:
        st.session_state["last_error"] = ""

    try:

        sample = read_esp_sample()

        if sample is not None:

            temperature_value, vibration_value = sample

            save_readings(
                temperature_value,
                vibration_value
            )

            st.session_state["serial_status"] = "CONNECTED"

            st.session_state["last_update"] = (
                datetime.now(timezone.utc).strftime(
                    "%H:%M:%S UTC"
                )
            )

            st.session_state["last_error"] = ""

    except serial.SerialException as error:

        st.session_state["serial_status"] = "DISCONNECTED"
        st.session_state["last_error"] = str(error)

    except Exception as error:

        st.session_state["last_error"] = str(error)

    # -----------------------------------------------
    # B. AUTOMATICALLY LOAD MYSQL HISTORY
    # -----------------------------------------------

    try:

        history = get_history()

    except Exception as error:

        st.error(
            f"MySQL database connection failed: {error}"
        )

        st.info(
            "Check that MySQL is running in XAMPP "
            "and that the database is available."
        )

        return

    # -----------------------------------------------
    # C. MONITORING STATUS
    # -----------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "ESP8266 Connection",
            st.session_state["serial_status"]
        )

    with col2:

        st.metric(
            "Monitoring Interval",
            "2 seconds"
        )

    with col3:

        st.metric(
            "Last Data Received",
            st.session_state["last_update"]
        )

    st.caption(
        "Automatic sensor acquisition and MySQL storage are active. "
        "Keep this dashboard open for live updates."
    )

    if st.session_state["last_error"]:

        st.warning(
            f"Connection or collection message: "
            f"{st.session_state['last_error']}"
        )

    st.divider()

    # -----------------------------------------------
    # D. HANDLE EMPTY DATABASE
    # -----------------------------------------------

    if history.empty:

        st.info(
            "Waiting for the first complete sensor reading "
            "from the ESP8266..."
        )

        st.warning(
            "Check the USB cable, COM8 and Arduino Serial Monitor."
        )

        st.metric(
            "Stored Measurement Windows",
            0
        )

        return

    # -----------------------------------------------
    # E. GET LATEST SENSOR VALUES
    # -----------------------------------------------

    latest = history.iloc[-1]

    temperature = float(
        latest["temperature_c"]
    )

    vibration = int(
        latest["vibration_count"]
    )

    # -----------------------------------------------
    # F. AI PREDICTION
    # -----------------------------------------------

    if model_available:

        try:

            input_data = pd.DataFrame({
                "vibration_count": [vibration]
            })

            prediction = str(
                model.predict(input_data)[0]
            )

        except Exception as error:

            prediction = "PREDICTION ERROR"

            st.error(
                f"AI prediction failed: {error}"
            )

    else:

        prediction = "MODEL NOT AVAILABLE"

    # -----------------------------------------------
    # G. OVERVIEW PAGE
    # -----------------------------------------------

    if page == "Overview":

        st.subheader("📊 System Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "🌡️ Temperature",
            f"{temperature:.2f} °C"
        )

        c2.metric(
            "📳 Vibration Events",
            vibration,
            "Per 2-second window"
        )

        c3.metric(
            "🤖 AI Prediction",
            prediction
        )

        c4.metric(
            "🗄️ Measurement Windows",
            len(history)
        )

        st.divider()

        st.subheader("🚦 Machine Condition")

        if prediction == "STABLE":

            st.success(
                "SYSTEM CONDITION: STABLE",
                icon="✅"
            )

        elif prediction == "DISTURBED":

            st.error(
                "SYSTEM CONDITION: DISTURBED",
                icon="⚠️"
            )

        else:

            st.warning(
                "AI prediction is currently unavailable."
            )

        st.caption(
            "The AI classifier uses vibration_count as its input. "
            "Temperature is monitored separately."
        )

        st.divider()

        # Temperature chart

        st.subheader("🌡️ Temperature Trend")

        temperature_data = history[
            ["recorded_at_utc", "temperature_c"]
        ].dropna()

        temperature_chart = create_dark_chart(
            data=temperature_data,
            x_column="recorded_at_utc",
            y_column="temperature_c",
            y_title="Temperature (°C)",
            line_color="#42ddc0"
        )

        st.altair_chart(
            temperature_chart,
            use_container_width=True
        )

        st.divider()

        # Vibration chart

        st.subheader("📳 Vibration Trend")

        vibration_data = history[
            ["recorded_at_utc", "vibration_count"]
        ].dropna()

        vibration_chart = create_dark_chart(
            data=vibration_data,
            x_column="recorded_at_utc",
            y_column="vibration_count",
            y_title="Vibration Events",
            line_color="#42a5ff"
        )

        st.altair_chart(
            vibration_chart,
            use_container_width=True
        )

    # -----------------------------------------------
    # H. SENSOR MONITORING PAGE
    # -----------------------------------------------

    elif page == "Sensor Monitoring":

        st.subheader("🔍 Sensor Monitoring")

        st.info(
            "Live readings are collected automatically "
            "approximately every two seconds."
        )

        left, right = st.columns(2)

        with left:

            st.metric(
                "🌡️ DS18B20 Temperature",
                f"{temperature:.2f} °C"
            )

        with right:

            st.metric(
                "📳 SW-420 Vibration Count",
                vibration
            )

        st.divider()

        st.subheader("Latest Sensor Information")

        st.write(
            "**Latest recorded time:**",
            latest["recorded_at_utc"]
        )

        st.write(
            "**Temperature unit:** Celsius (°C)"
        )

        st.write(
            "**Vibration unit:** Trigger events per 2-second window"
        )

        st.divider()

        st.subheader("Recent Sensor Readings")

        st.dataframe(
            history.tail(20).sort_values(
                "recorded_at_utc",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    # -----------------------------------------------
    # I. READING HISTORY PAGE
    # -----------------------------------------------

    elif page == "Reading History":

        st.subheader("🗄️ MySQL Reading History")

        st.write(
            "Sensor readings stored in the "
            "smart_motor_monitoring database."
        )

        st.metric(
            "Available Measurement Windows",
            len(history)
        )

        st.divider()

        st.dataframe(
            history.sort_values(
                "recorded_at_utc",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        csv_data = history.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Reading History CSV",
            data=csv_data,
            file_name="motor_reading_history.csv",
            mime="text/csv",
            use_container_width=True
        )

    # -----------------------------------------------
    # J. AI INFORMATION PAGE
    # -----------------------------------------------

    elif page == "AI Information":

        st.subheader("🤖 Artificial Intelligence Model")

        st.markdown(
            """
            This project uses a Decision Tree Classifier
            to identify the staged sensor condition.

            **Input feature:** vibration_count

            **Output classes:**
            - STABLE
            - DISTURBED
            """
        )

        st.divider()

        st.subheader("Saved Model")

        st.write("Model file:")

        st.code(
            str(MODEL_PATH)
        )

        if model_available:

            st.success(
                "Saved AI model loaded successfully."
            )

        else:

            st.error(
                "The saved AI model could not be loaded."
            )

        st.divider()

        st.subheader("Latest AI Prediction")

        st.write({
            "vibration_count": vibration
        })

        if prediction == "STABLE":

            st.success(
                f"Prediction: {prediction}"
            )

        elif prediction == "DISTURBED":

            st.error(
                f"Prediction: {prediction}"
            )

        else:

            st.warning(
                f"Prediction: {prediction}"
            )

        st.divider()

        st.subheader("Final Test Performance")

        m1, m2, m3, m4 = st.columns(4)

        m1.metric("Accuracy", "100%")
        m2.metric("Precision", "100%")
        m3.metric("Recall", "100%")
        m4.metric("F1-score", "100%")

        st.caption(
            "These metrics come from the 62 samples in the "
            "untouched final test sessions. They describe "
            "this experimental dataset and do not guarantee "
            "performance on real industrial motors."
        )

        st.divider()

        st.subheader("Model Limitations")

        st.warning(
            "This is an educational prototype. The classifier "
            "uses vibration trigger counts from the SW-420 sensor. "
            "It is not a certified industrial motor fault diagnosis system."
        )

    # -----------------------------------------------
    # K. FOOTER
    # -----------------------------------------------

    st.divider()

    st.markdown(
    """
<div style="text-align:center; padding:15px;">
    <b style="color:#42ddc0;">SMART MOTOR MONITORING</b>
    <br>
    Educational Mechatronics Project
    <br>
    ESP8266 • DS18B20 • SW-420 • MySQL • Machine Learning
    <br><br>
    Educational use only — not certified industrial fault diagnosis.
</div>
""",
    unsafe_allow_html=True,
)



# =====================================================
# 13. START AUTOMATIC MONITORING
# =====================================================

@st.fragment(run_every="2s")
def automatic_monitoring():
    live_dashboard()


automatic_monitoring()
