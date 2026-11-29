
import os
import sys
import json
import streamlit as st

# ==================================================
# PATHS AND MODEL IMPORT
# ==================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")
REPORT_PATH = os.path.join(BASE_DIR, "reports", "model_results.json")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from predict import prepare_order, predict_delivery


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="DeliveryIQ | Delivery Optimization",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS
# ==================================================


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    color-scheme: light;
}

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: #F3F6FA !important;
    color: #182D4A !important;
}

[data-testid="stAppViewContainer"] section.main,
[data-testid="stMain"],
[data-testid="stMain"] > div {
    background: #F3F6FA !important;
    color: #182D4A !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] span,
[data-testid="stMain"] label,
[data-testid="stMain"] li,
[data-testid="stMain"] .stMarkdown,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] {
    color: #263B53;
}

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: #182D4A !important;
    font-weight: 700 !important;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: #111C32 !important;
}

[data-testid="stSidebar"] * {
    color: #E6EDF7 !important;
}

[data-testid="stSidebar"] hr {
    border-color: #33415C;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B9C7DA !important;
}

.hero {
    background: linear-gradient(120deg, #14243E, #233E62);
    padding: 30px 34px;
    border-radius: 18px;
    color: white !important;
    margin-bottom: 25px;
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 31px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #D5E2F1 !important;
    font-size: 14px;
}

.eyebrow {
    color: #72D7C3 !important;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.metric-card, .panel {
    background: #FFFFFF !important;
    border: 1px solid #E5EAF1;
    border-radius: 15px;
    padding: 22px;
    margin-bottom: 18px;
    box-shadow: 0 3px 12px rgba(20, 40, 70, 0.045);
}

.metric-label {
    color: #53657B !important;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .7px;
}

.metric-value {
    color: #182D4A !important;
    font-size: 27px;
    font-weight: 800;
    margin-top: 12px;
}

.metric-note {
    color: #687B91 !important;
    font-size: 11px;
    margin-top: 5px;
}

.panel-title {
    color: #182D4A !important;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 5px;
}

.panel-subtitle {
    color: #687B91 !important;
    font-size: 12px;
    margin-bottom: 18px;
}

.panel p, .panel b {
    color: #344960 !important;
}

.result-number {
    font-size: 39px;
    font-weight: 800;
    color: #087D69 !important;
}

.result-unit {
    color: #53657B !important;
    font-size: 13px;
}

.risk-low {
    background: #E4F6EF;
    color: #08764E !important;
    padding: 12px 15px;
    border-radius: 10px;
    font-weight: 700;
}

.risk-high {
    background: #FCE8E8;
    color: #B42318 !important;
    padding: 12px 15px;
    border-radius: 10px;
    font-weight: 700;
}

.risk-medium {
    background: #FFF3D9;
    color: #946200 !important;
    padding: 12px 15px;
    border-radius: 10px;
    font-weight: 700;
}

div.stButton > button,
div.stFormSubmitButton > button {
    background: #167D6B !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 9px;
    padding: 11px 18px;
    font-weight: 700;
    width: 100%;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #116655 !important;
    color: #FFFFFF !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTimeInput input {
    background: #FFFFFF !important;
    color: #182D4A !important;
    border-radius: 8px;
}

[data-testid="stSelectbox"] div,
[data-testid="stRadio"] label {
    color: #263B53 !important;
}

div[data-testid="stMetric"] {
    background: #FFFFFF !important;
    color: #182D4A !important;
    padding: 15px;
    border: 1px solid #E5EAF1;
    border-radius: 12px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)



# ==================================================
# LOAD ACTUAL MODEL METRICS
# ==================================================

def load_metrics():

    if not os.path.exists(REPORT_PATH):
        return {}

    try:
        with open(REPORT_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return {}


metrics = load_metrics()


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        "<h2 style='color:white;'>🚚 DeliveryIQ</h2>",
        unsafe_allow_html=True
    )

    st.caption("DELIVERY INTELLIGENCE PLATFORM")

    st.divider()

    page = st.radio(
    "MAIN MENU",
    [
        "Overview",
        "Delivery Prediction",
        "Model Analytics",
        "About Project"
    ],
    key="selected_page"
)

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.success("Prediction model loaded")

    st.caption("Machine Learning Engine")
    st.caption("Version 1.0.0")

    st.divider()

    st.caption("Delivery Time & Cost Optimization")
    st.caption("Academic Project | 2026")


# ==================================================
# REUSABLE HERO
# ==================================================

def show_hero(title, subtitle):

    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">DELIVERY INTELLIGENCE PLATFORM</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# REUSABLE METRIC CARD
# ==================================================

def metric_card(label, value, note):

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# OVERVIEW PAGE
# ==================================================


if page == "Overview":

    show_hero(
        "Welcome to DeliveryIQ",
        "Your intelligent food delivery prediction and optimization platform."
    )

    st.markdown("### PLATFORM OVERVIEW")
    st.caption("Machine learning insights and delivery performance")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("TEST MAE", "4.733 min", "Mean absolute error")

    with c2:
        metric_card("TEST RMSE", "5.985 min", "Prediction error")

    with c3:
        metric_card("MODEL R²", "92.25%", "Model test score")

    with c4:
        metric_card("INTERVAL COVERAGE", "95.33%", "Observed test coverage")

    st.markdown("---")

    left, right = st.columns([1.5, 1])

    with left:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">⚡ Delivery Intelligence Workflow</div>
            <div class="panel-subtitle">
                How DeliveryIQ processes a food delivery order
            </div>
            <p>📦 <b>01. Order Information</b></p>
            <p>Collect order time, restaurant and customer locations.</p>
            <hr>
            <p>🤖 <b>02. AI Delivery Prediction</b></p>
            <p>Use the trained Random Forest model to estimate delivery time.</p>
            <hr>
            <p>📊 <b>03. Uncertainty Estimation</b></p>
            <p>Calculate lower and upper prediction limits.</p>
            <hr>
            <p>🎯 <b>04. Deadline Assessment</b></p>
            <p>Determine whether the order is at risk of missing its deadline.</p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">🟢 System Status</div>
            <div class="panel-subtitle">Current implementation status</div>
            <p>🟢 Machine learning model</p>
            <p>🟢 Prediction engine</p>
            <p>🟢 Prediction intervals</p>
            <p>🟢 Deadline risk assessment</p>
            <p>🟡 Order batching</p>
            <p>🟡 Rider assignment</p>
            <p>🟡 Route optimization</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### QUICK ACCESS")

    q1, q2 = st.columns(2)

    with q1:
        if st.button("🚀 START DELIVERY PREDICTION"):
            st.session_state["selected_page"] = "Delivery Prediction"
            st.rerun()

    with q2:
        if st.button("📈 VIEW MODEL ANALYTICS"):
            st.session_state["selected_page"] = "Model Analytics"
            st.rerun()



# ==================================================
# DELIVERY PREDICTION PAGE
# ==================================================

elif page == "Delivery Prediction":

    show_hero(
        "Delivery Time Prediction",
        "Enter order details to estimate delivery time and customer deadline risk."
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">Create a delivery prediction</div>
        <div class="panel-subtitle">
            Provide the order, location, traffic and rider information.
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("prediction_form"):

        st.markdown("#### 01 — Order Information")

        col1, col2 = st.columns(2)

        with col1:

            order_date = st.date_input("Order Date")

            order_time = st.time_input("Order Time")

            restaurant_area = st.text_input(
                "Restaurant Area", "Indiranagar"
            )

            customer_area = st.text_input(
                "Customer Area", "Koramangala"
            )

            distance = st.number_input(
                "Restaurant to Customer Distance (KM)",
                min_value=0.1,
                max_value=100.0,
                value=5.5,
                step=0.5
            )

            preparation_time = st.number_input(
                "Food Preparation Time (Minutes)",
                min_value=1,
                max_value=180,
                value=18
            )

        with col2:

            traffic = st.selectbox(
                "Traffic Level",
                ["Low", "Medium", "High"]
            )

            weather = st.selectbox(
                "Weather",
                ["Clear", "Rainy", "Cloudy", "Stormy"]
            )

            rider_availability = st.selectbox(
                "Rider Availability",
                ["Available", "Busy", "Limited"]
            )

            rider_distance = st.number_input(
                "Rider to Restaurant Distance (KM)",
                min_value=0.0,
                max_value=100.0,
                value=2.0,
                step=0.5
            )

        st.divider()

        st.markdown("#### 02 — Location Coordinates")

        col3, col4 = st.columns(2)

        with col3:

            st.markdown("**Restaurant Location**")

            restaurant_latitude = st.number_input(
                "Restaurant Latitude",
                value=12.9784,
                format="%.6f"
            )

            restaurant_longitude = st.number_input(
                "Restaurant Longitude",
                value=77.6408,
                format="%.6f"
            )

        with col4:

            st.markdown("**Customer Location**")

            customer_latitude = st.number_input(
                "Customer Latitude",
                value=12.9352,
                format="%.6f"
            )

            customer_longitude = st.number_input(
                "Customer Longitude",
                value=77.6245,
                format="%.6f"
            )

        st.divider()

        st.markdown("#### 03 — Customer Deadline")

        customer_deadline = st.number_input(
            "Maximum acceptable delivery time (Minutes)",
            min_value=1,
            max_value=300,
            value=60
        )

        submitted = st.form_submit_button(
            "⚡ GENERATE DELIVERY PREDICTION"
        )

    if submitted:

        try:

            features = prepare_order(
                order_date=order_date.strftime("%Y-%m-%d"),
                order_time=order_time.strftime("%H:%M"),

                restaurant_area=restaurant_area,
                customer_area=customer_area,

                distance_km=distance,
                preparation_time=preparation_time,

                traffic=traffic,
                weather=weather,

                restaurant_latitude=restaurant_latitude,
                restaurant_longitude=restaurant_longitude,

                customer_latitude=customer_latitude,
                customer_longitude=customer_longitude,

                rider_distance=rider_distance,
                rider_availability=rider_availability
            )

            result = predict_delivery(
                features,
                customer_deadline
            )

            st.divider()

            st.markdown("### PREDICTION RESULT")

            r1, r2 = st.columns([1.3, 1])

            with r1:

                st.markdown(f"""
                <div class="panel">
                    <div class="metric-label">
                        PREDICTED DELIVERY TIME
                    </div>
                    <div class="result-number">
                        {result['predicted_delivery_time']}
                    </div>
                    <div class="result-unit">
                        Minutes
                    </div>
                    <hr>
                    <p><b>Lower estimate:</b>
                    {result['lower_prediction']} min</p>
                    <p><b>Upper estimate:</b>
                    {result['upper_prediction']} min</p>
                    <p><b>Customer deadline:</b>
                    {result['customer_deadline']} min</p>
                </div>
                """, unsafe_allow_html=True)

            with r2:

                risk = result["deadline_risk"]

                if risk == "LOW":
                    risk_class = "risk-low"
                    risk_label = "LOW RISK"

                elif risk == "HIGH":
                    risk_class = "risk-high"
                    risk_label = "HIGH RISK"

                else:
                    risk_class = "risk-medium"
                    risk_label = "MODERATE / UNCERTAIN"

                st.markdown(f"""
                <div class="panel">
                    <div class="metric-label">
                        DEADLINE RISK ASSESSMENT
                    </div>
                    <br>
                    <div class="{risk_class}">
                        {risk_label}
                    </div>
                    <br>
                    <p style="color:#526174;font-size:13px;">
                        {result['explanation']}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("#### Prediction Interval")

            st.caption(
                "The interval represents the model's calibrated "
                "uncertainty range, not a guaranteed delivery window."
            )

            st.write(
                f"{result['lower_prediction']} min  —  "
                f"{result['upper_prediction']} min"
            )

        except Exception as error:

            st.error(f"Prediction failed: {error}")


# ==================================================
# MODEL ANALYTICS PAGE
# ==================================================

elif page == "Model Analytics":

    show_hero(
        "Model Analytics",
        "Review the trained model's actual validation and test performance."
    )

    st.markdown("### FINAL TEST PERFORMANCE")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("MAE", "4.733 min", "Mean Absolute Error")

    with c2:
        metric_card("RMSE", "5.985 min", "Root Mean Squared Error")

    with c3:
        metric_card("R² SCORE", "0.9225", "Coefficient of determination")

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">Validation Model Comparison</div>
            <div class="panel-subtitle">
                Validation MAE — lower is better
            </div>
            <p><b>Linear Regression</b></p>
            """, unsafe_allow_html=True)

        st.progress(1.0)

        st.write("5.343 minutes")

        st.markdown("**Random Forest**")

        st.progress(5.064 / 6.0)

        st.write("5.064 minutes")

        st.markdown("</div>", unsafe_allow_html=True)

    with right:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">Prediction Interval</div>
            <div class="panel-subtitle">
                Calibrated uncertainty estimation
            </div>
            <p><b>Nominal coverage:</b> 90%</p>
            <p><b>Observed test coverage:</b> 95.33%</p>
            <p><b>Interval radius:</b> ±12.09 minutes</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### TRAINING DATA DISTRIBUTION")

    split_names = ["Training", "Validation", "Calibration", "Testing"]
    split_values = [600, 150, 100, 150]

    st.bar_chart(
        {"Number of Orders": split_values},
        x=split_names,
        y="Number of Orders"
    )

    st.caption(
        "Dataset contains 1,000 records, divided into four subsets."
    )

    with st.expander("View saved training report"):

        if metrics:
            st.json(metrics)
        else:
            st.warning("Training report not available.")


# ==================================================
# ABOUT PROJECT PAGE
# ==================================================

elif page == "About Project":

    show_hero(
        "About DeliveryIQ",
        "An intelligent framework for food delivery time and cost optimization."
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">Project Overview</div>
        <p>
        This project develops a machine learning and optimization
        framework for improving food delivery operations.
        It combines delivery-time prediction, uncertainty estimation,
        order batching, rider assignment and route optimization.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### PROJECT OBJECTIVES")

    objectives = [
        "Develop a machine learning model to predict delivery time with uncertainty.",
        "Implement uncertainty-aware order batching to reduce deadline violations.",
        "Optimize rider assignment and delivery routes using time and operating cost.",
        "Evaluate the system against baseline approaches using measurable metrics."
    ]

    for i, objective in enumerate(objectives, 1):

        st.markdown(f"""
        <div class="panel">
            <b>OBJECTIVE {i}</b>
            <p>{objective}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### TECHNOLOGIES")

    st.write(
        "Python · Scikit-learn · Random Forest · Streamlit · "
        "NumPy · Optimization Algorithms"
    )


# ==================================================
# FOOTER
# ==================================================

st.markdown("""
<br>
<hr>
<p style="text-align:center;color:#8A98AA;font-size:11px;">
    DELIVERYIQ | DELIVERY TIME & COST OPTIMIZATION |
    MACHINE LEARNING PROJECT | 2026
</p>
""", unsafe_allow_html=True)
