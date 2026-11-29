
import { useEffect, useState } from "react";
import axios from "axios";
import {
  Activity, ArrowRight, BarChart3, Clock3, Database,
  Gauge, LayoutDashboard, MapPin, Package, RefreshCw,
  ShieldCheck, Sparkles, TrendingUp, Truck, Utensils,
  CloudSun, CalendarDays, AlertTriangle, CheckCircle2,
  CircleHelp, Zap, IndianRupee, Target, Wallet,
  ArrowDownRight
} from "lucide-react";
import "./index.css";

const API = "http://127.0.0.1:8000";

const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

const initialForm = {
  order_date: today(),
  order_time: "19:30",
  restaurant_area: "Indiranagar",
  customer_area: "Koramangala",
  distance_km: 5.5,
  preparation_time: 18,
  traffic: "High",
  weather: "Clear",
  restaurant_latitude: 12.9784,
  restaurant_longitude: 77.6408,
  customer_latitude: 12.9352,
  customer_longitude: 77.6245,
  rider_distance: 2,
  rider_availability: "Available",
  customer_deadline: 60
};

const initialCostForm = {
  estimated_travel_time: 25,
  route_distance: 5.5,
  batch_size: 1
};

function App() {
  const [page, setPage] = useState("Overview");

  const [health, setHealth] = useState(null);
  const [healthLoading, setHealthLoading] = useState(true);

  const [analytics, setAnalytics] = useState(null);
  const [analyticsError, setAnalyticsError] = useState("");
  const [analyticsLoading, setAnalyticsLoading] = useState(true);

  const [costAnalytics, setCostAnalytics] = useState(null);
  const [costAnalyticsError, setCostAnalyticsError] = useState("");
  const [costAnalyticsLoading, setCostAnalyticsLoading] = useState(true);

  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [costForm, setCostForm] = useState(initialCostForm);
  const [costPrediction, setCostPrediction] = useState(null);
  const [optimization, setOptimization] = useState(null);
  const [costError, setCostError] = useState("");
  const [costLoading, setCostLoading] = useState(false);
  const [optimizationLoading, setOptimizationLoading] = useState(false);

  // --------------------------------------------------
  // HEALTH CHECK
  // --------------------------------------------------

  const checkHealth = async () => {
    setHealthLoading(true);

    try {
      const response = await axios.get(`${API}/api/health`);
      setHealth(response.data);
    } catch {
      setHealth(null);
    } finally {
      setHealthLoading(false);
    }
  };

  // --------------------------------------------------
  // DELIVERY ANALYTICS
  // --------------------------------------------------

  const loadAnalytics = async () => {
    setAnalyticsLoading(true);
    setAnalyticsError("");

    try {
      const response = await axios.get(`${API}/api/analytics`);
      setAnalytics(response.data.analytics);
    } catch (err) {
      setAnalyticsError(
        err.response?.data?.detail ||
        "Unable to load delivery model analytics."
      );
    } finally {
      setAnalyticsLoading(false);
    }
  };

  // --------------------------------------------------
  // COST ANALYTICS
  // --------------------------------------------------

  const loadCostAnalytics = async () => {
    setCostAnalyticsLoading(true);
    setCostAnalyticsError("");

    try {
      const response = await axios.get(`${API}/api/cost/analytics`);
      setCostAnalytics(response.data.analytics);
    } catch (err) {
      setCostAnalyticsError(
        err.response?.data?.detail ||
        "Unable to load cost model analytics."
      );
    } finally {
      setCostAnalyticsLoading(false);
    }
  };

  useEffect(() => {
    checkHealth();
    loadAnalytics();
    loadCostAnalytics();
  }, []);

  // --------------------------------------------------
  // FORM UPDATES
  // --------------------------------------------------

  const update = (event) => {
    const { name, value, type } = event.target;

    setForm((current) => ({
      ...current,
      [name]: type === "number" ? Number(value) : value
    }));

    setResult(null);
    setCostPrediction(null);
    setOptimization(null);
  };

  const updateCost = (event) => {
    const { name, value, type } = event.target;

    setCostForm((current) => ({
      ...current,
      [name]: type === "number" ? Number(value) : value
    }));

    setCostPrediction(null);
    setOptimization(null);
  };

  // --------------------------------------------------
  // DELIVERY TIME PREDICTION
  // --------------------------------------------------

  const submitPrediction = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);
    setCostPrediction(null);
    setOptimization(null);

    try {
      const response = await axios.post(`${API}/api/predict`, form);
      setResult(response.data.prediction);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Could not connect to the prediction service."
      );
    } finally {
      setLoading(false);
    }
  };

  // --------------------------------------------------
  // COST REQUEST
  // --------------------------------------------------

  const getCostPayload = () => ({
    distance_km: Number(form.distance_km),
    preparation_time: Number(form.preparation_time),
    rider_distance: Number(form.rider_distance),
    estimated_travel_time: Number(costForm.estimated_travel_time),
    route_distance: Number(costForm.route_distance),
    traffic: form.traffic,
    weather: form.weather,
    rider_availability: form.rider_availability,
    batch_size: Number(costForm.batch_size)
  });

  // --------------------------------------------------
  // COST PREDICTION
  // --------------------------------------------------

  const submitCostPrediction = async () => {
    setCostLoading(true);
    setCostError("");
    setCostPrediction(null);
    setOptimization(null);

    try {
      const response = await axios.post(
        `${API}/api/cost/predict`,
        getCostPayload()
      );

      setCostPrediction(response.data.cost_prediction);
    } catch (err) {
      setCostError(
        err.response?.data?.detail ||
        "Could not generate the cost prediction."
      );
    } finally {
      setCostLoading(false);
    }
  };

  // --------------------------------------------------
  // COST OPTIMIZATION
  // --------------------------------------------------

  const submitOptimization = async () => {
    setCostError("");
    setOptimization(null);

    if (!result) {
      setCostError(
        "Generate a fresh delivery time prediction first. Optimization uses its predicted and upper delivery times."
      );
      return;
    }

    setOptimizationLoading(true);

    try {
      const payload = {
        ...getCostPayload(),
        predicted_delivery_time: Number(result.predicted_delivery_time),
        upper_prediction: Number(result.upper_prediction),
        customer_deadline: Number(form.customer_deadline)
      };

      const response = await axios.post(
        `${API}/api/cost/optimize`,
        payload
      );

      setOptimization(response.data.optimization);
    } catch (err) {
      setCostError(
        err.response?.data?.detail ||
        "Could not complete cost optimization."
      );
    } finally {
      setOptimizationLoading(false);
    }
  };

  // --------------------------------------------------
  // HELPERS
  // --------------------------------------------------

  const riskClass = result?.deadline_risk?.startsWith("LOW")
    ? "low"
    : result?.deadline_risk?.startsWith("HIGH")
      ? "high"
      : "moderate";

  const navItems = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Delivery Prediction", icon: Gauge },
    { name: "Cost Optimization", icon: TrendingUp },
    { name: "Model Analytics", icon: BarChart3 },
    { name: "About Project", icon: CircleHelp }
  ];

  const formatMetric = (value, digits = 3) =>
    Number(value).toFixed(digits);

  const money = (value) =>
    `₹${Number(value).toFixed(2)}`;

  const selectedOption = optimization?.recommended_option;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <Truck size={23} />
          </div>
          <div>
            <div className="brand-name">
              Delivery<span>IQ</span>
            </div>
            <div className="brand-caption">INTELLIGENCE PLATFORM</div>
          </div>
        </div>

        <div className="side-label">WORKSPACE</div>

        <nav className="nav-list">
          {navItems.map(({ name, icon: Icon }) => (
            <button
              key={name}
              className={`nav-item ${page === name ? "active" : ""}`}
              onClick={() => setPage(name)}
            >
              <Icon size={18} />
              <span>{name}</span>
              {page === name && <span className="nav-indicator" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-card">
            <div className="system-card-top">
              <span className="pulse-dot" />
              <span>System status</span>
            </div>

            <strong>
              {health?.status === "online"
                ? "All systems operational"
                : "Connection unavailable"}
            </strong>

            <p>DeliveryIQ prediction services</p>

            <button onClick={checkHealth} className="refresh-link">
              <RefreshCw size={13} /> Refresh status
            </button>
          </div>

          <div className="sidebar-footer">
            <div className="avatar">DI</div>
            <div>
              <strong>DeliveryIQ</strong>
              <span>ML Operations</span>
            </div>
            <span className="footer-dots">•••</span>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="crumb-slash">/</span>
            <strong>{page}</strong>
          </div>

          <div className="topbar-right">
            <div className="live-indicator">
              <span className="pulse-dot" />
              {health?.status === "online" ? "API Connected" : "API Offline"}
            </div>

            <div className="top-date">
              <CalendarDays size={15} />
              {new Date().toLocaleDateString("en-IN", {
                day: "2-digit",
                month: "short",
                year: "numeric"
              })}
            </div>
          </div>
        </header>

        {/* =================================================
            OVERVIEW PAGE
        ================================================= */}

        {page === "Overview" && (
          <section className="page-content">
            <div className="welcome-row">
              <div>
                <div className="eyebrow">
                  <Sparkles size={14} />
                  DELIVERY OPERATIONS INTELLIGENCE
                </div>
                <h1>Good to see you.</h1>
                <p className="subtitle">
                  Monitor delivery performance, predict arrival times and
                  optimize operating costs.
                </p>
              </div>

              <button
                className="primary-button"
                onClick={() => setPage("Delivery Prediction")}
              >
                New prediction <ArrowRight size={17} />
              </button>
            </div>

            <div className="hero-panel">
              <div className="hero-copy">
                <div className="hero-tag">
                  <Zap size={13} /> MACHINE LEARNING POWERED
                </div>

                <h2>
                  Make every delivery
                  <br />
                  <span>more predictable.</span>
                </h2>

                <p>
                  Estimate delivery times, understand deadline risk and
                  identify cost-efficient delivery scenarios with your
                  trained machine learning models.
                </p>

                <button
                  className="hero-button"
                  onClick={() => setPage("Delivery Prediction")}
                >
                  Run a prediction <ArrowRight size={16} />
                </button>
              </div>

              <div className="hero-visual">
                <div className="orbit orbit-one" />
                <div className="orbit orbit-two" />
                <div className="hero-icon">
                  <Truck size={58} strokeWidth={1.25} />
                </div>
                <div className="floating-chip chip-top">
                  <Activity size={15} /> ML inference
                </div>
                <div className="floating-chip chip-bottom">
                  <Clock3 size={15} /> Time and cost
                </div>
                <div className="hero-glow" />
              </div>
            </div>

            <div className="section-heading">
              <div>
                <h3>System overview</h3>
                <p>Live connection and model availability</p>
              </div>
              <span className="updated-label">
                <span className="pulse-dot" /> LIVE STATUS
              </span>
            </div>

            <div className="metric-grid">
              <div className="metric-card">
                <div className="metric-top">
                  <span>Backend service</span>
                  <div className="metric-icon blue">
                    <Activity size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {healthLoading
                    ? "Checking..."
                    : health?.status === "online"
                      ? "Online"
                      : "Offline"}
                </div>
                <div className="metric-foot">
                  <span className={health?.status === "online" ? "status-good" : "status-bad"} />
                  FastAPI connection
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-top">
                  <span>Delivery model</span>
                  <div className="metric-icon purple">
                    <Database size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {healthLoading
                    ? "Checking..."
                    : health?.delivery_time_model_found
                      ? "Available"
                      : "Not found"}
                </div>
                <div className="metric-foot">
                  <span className={health?.delivery_time_model_found ? "status-good" : "status-bad"} />
                  Delivery time model
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-top">
                  <span>Cost model</span>
                  <div className="metric-icon green">
                    <Wallet size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {healthLoading
                    ? "Checking..."
                    : health?.delivery_cost_model_found
                      ? "Available"
                      : "Not found"}
                </div>
                <div className="metric-foot">
                  <span className={health?.delivery_cost_model_found ? "status-good" : "status-bad"} />
                  Delivery cost model
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-top">
                  <span>Latest prediction</span>
                  <div className="metric-icon orange">
                    <Clock3 size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {result ? `${result.predicted_delivery_time} min` : "—"}
                </div>
                <div className="metric-foot">This session</div>
              </div>
            </div>

            <div className="lower-grid">
              <div className="content-card">
                <div className="card-heading">
                  <div>
                    <h3>Quick actions</h3>
                    <p>Jump into your workflow</p>
                  </div>
                  <Zap size={18} />
                </div>

                <button
                  className="action-row"
                  onClick={() => setPage("Delivery Prediction")}
                >
                  <div className="action-icon">
                    <Gauge size={19} />
                  </div>
                  <div>
                    <strong>Predict delivery time</strong>
                    <span>Estimate arrival time and deadline risk</span>
                  </div>
                  <ArrowRight size={17} />
                </button>

                <button
                  className="action-row"
                  onClick={() => setPage("Cost Optimization")}
                >
                  <div className="action-icon purple">
                    <TrendingUp size={19} />
                  </div>
                  <div>
                    <strong>Optimize delivery cost</strong>
                    <span>Compare operating costs and potential savings</span>
                  </div>
                  <ArrowRight size={17} />
                </button>

                <button
                  className="action-row"
                  onClick={() => setPage("Model Analytics")}
                >
                  <div className="action-icon">
                    <BarChart3 size={19} />
                  </div>
                  <div>
                    <strong>Explore model analytics</strong>
                    <span>Review model evaluation results</span>
                  </div>
                  <ArrowRight size={17} />
                </button>
              </div>

              <div className="content-card model-card">
                <div className="card-heading">
                  <div>
                    <h3>Model connections</h3>
                    <p>Local inference environment</p>
                  </div>
                  <ShieldCheck size={19} />
                </div>

                <div className="model-file">
                  <div className="file-icon">
                    <Database size={20} />
                  </div>
                  <div>
                    <strong>delivery_time_model.joblib</strong>
                    <span>Delivery time pipeline</span>
                  </div>
                  <span className={health?.delivery_time_model_found ? "file-check" : "file-missing"}>
                    {health?.delivery_time_model_found ? "FOUND" : "MISSING"}
                  </span>
                </div>

                <div className="model-file">
                  <div className="file-icon">
                    <Wallet size={20} />
                  </div>
                  <div>
                    <strong>delivery_cost_model.joblib</strong>
                    <span>Operating cost pipeline</span>
                  </div>
                  <span className={health?.delivery_cost_model_found ? "file-check" : "file-missing"}>
                    {health?.delivery_cost_model_found ? "FOUND" : "MISSING"}
                  </span>
                </div>

                <div className="model-note">
                  Both trained models are connected through your FastAPI backend.
                </div>
              </div>
            </div>
          </section>
        )}

        {/* =================================================
            DELIVERY PREDICTION PAGE
        ================================================= */}

        {page === "Delivery Prediction" && (
          <section className="page-content">
            <div className="page-title-row">
              <div>
                <div className="eyebrow">
                  <Gauge size={14} /> ML PREDICTION ENGINE
                </div>
                <h1>Delivery prediction</h1>
                <p className="subtitle">
                  Enter order and delivery details to estimate arrival time.
                </p>
              </div>

              <div className="live-indicator">
                <span className="pulse-dot" />
                {health?.delivery_time_model_found ? "Model ready" : "Model unavailable"}
              </div>
            </div>

            <div className="prediction-layout">
              <form
                className="content-card prediction-form"
                onSubmit={submitPrediction}
              >
                <div className="form-heading">
                  <div>
                    <h3>Order information</h3>
                    <p>Provide the details for this delivery</p>
                  </div>
                  <Package size={20} />
                </div>

                <div className="form-section-title">
                  <Utensils size={15} /> ORDER DETAILS
                </div>

                <div className="form-grid">
                  <Field label="Order date" name="order_date" type="date" value={form.order_date} onChange={update} />
                  <Field label="Order time" name="order_time" type="time" value={form.order_time} onChange={update} />
                  <Field label="Restaurant area" name="restaurant_area" value={form.restaurant_area} onChange={update} />
                  <Field label="Customer area" name="customer_area" value={form.customer_area} onChange={update} />
                  <Field label="Delivery distance (km)" name="distance_km" type="number" step="0.1" min="0.1" value={form.distance_km} onChange={update} />
                  <Field label="Food preparation (min)" name="preparation_time" type="number" min="0" value={form.preparation_time} onChange={update} />
                </div>

                <div className="form-section-title">
                  <CloudSun size={15} /> DELIVERY CONDITIONS
                </div>

                <div className="form-grid">
                  <SelectField label="Traffic level" name="traffic" value={form.traffic} onChange={update} options={["Low", "Medium", "High", "Jam"]} />
                  <SelectField label="Weather" name="weather" value={form.weather} onChange={update} options={["Clear", "Sunny", "Cloudy", "Fog", "Rainy", "Stormy"]} />
                  <Field label="Rider distance (km)" name="rider_distance" type="number" step="0.1" min="0" value={form.rider_distance} onChange={update} />
                  <SelectField label="Rider availability" name="rider_availability" value={form.rider_availability} onChange={update} options={["Available", "Busy", "Unavailable"]} />
                </div>

                <div className="form-section-title">
                  <MapPin size={15} /> LOCATION COORDINATES
                </div>

                <div className="form-grid four-grid">
                  <Field label="Restaurant latitude" name="restaurant_latitude" type="number" step="0.0001" value={form.restaurant_latitude} onChange={update} />
                  <Field label="Restaurant longitude" name="restaurant_longitude" type="number" step="0.0001" value={form.restaurant_longitude} onChange={update} />
                  <Field label="Customer latitude" name="customer_latitude" type="number" step="0.0001" value={form.customer_latitude} onChange={update} />
                  <Field label="Customer longitude" name="customer_longitude" type="number" step="0.0001" value={form.customer_longitude} onChange={update} />
                </div>

                <div className="form-section-title">
                  <Clock3 size={15} /> CUSTOMER EXPECTATION
                </div>

                <div className="form-grid">
                  <Field label="Customer deadline (minutes)" name="customer_deadline" type="number" min="1" value={form.customer_deadline} onChange={update} />
                </div>

                {error && (
                  <div className="error-message">
                    <AlertTriangle size={17} />
                    {String(error)}
                  </div>
                )}

                <button
                  className="primary-button predict-submit"
                  type="submit"
                  disabled={loading || !health?.delivery_time_model_found}
                >
                  {loading ? (
                    <>
                      <RefreshCw className="spin" size={17} />
                      Running model...
                    </>
                  ) : (
                    <>
                      Generate prediction <ArrowRight size={17} />
                    </>
                  )}
                </button>

                <p className="form-disclaimer">
                  Predictions are generated by your locally hosted trained ML model.
                </p>
              </form>

              <div className="result-column">
                <div className="content-card result-card">
                  <div className="result-heading">
                    <div>
                      <h3>Prediction results</h3>
                      <p>Model output for this order</p>
                    </div>
                    <div className="result-symbol">
                      <TrendingUp size={20} />
                    </div>
                  </div>

                  {!result && !loading && (
                    <div className="empty-result">
                      <div className="empty-illustration">
                        <Gauge size={36} />
                      </div>
                      <h4>Ready when you are</h4>
                      <p>
                        Generate a prediction to see estimated delivery time
                        and deadline assessment.
                      </p>
                    </div>
                  )}

                  {loading && (
                    <div className="loading-result">
                      <div className="loader-ring" />
                      <strong>Analysing delivery details</strong>
                      <span>Your ML model is generating an estimate...</span>
                    </div>
                  )}

                  {result && !loading && (
                    <div className="result-data">
                      <div className="prediction-number">
                        {result.predicted_delivery_time}
                        <span>min</span>
                      </div>

                      <div className="prediction-caption">
                        Estimated delivery time
                      </div>

                      <div className="range-box">
                        <div>
                          <span>Lower estimate</span>
                          <strong>{result.lower_prediction} min</strong>
                        </div>
                        <div className="range-divider" />
                        <div>
                          <span>Upper estimate</span>
                          <strong>{result.upper_prediction} min</strong>
                        </div>
                      </div>

                      <div className={`risk-panel ${riskClass}`}>
                        <div className="risk-title">
                          {riskClass === "low"
                            ? <CheckCircle2 size={19} />
                            : <AlertTriangle size={19} />}
                          <span>Deadline risk: {result.deadline_risk}</span>
                        </div>
                        <p>{result.explanation}</p>
                      </div>

                      <div className="deadline-detail">
                        <span>Customer deadline</span>
                        <strong>{result.customer_deadline} min</strong>
                      </div>

                      <div className="deadline-detail">
                        <span>Prediction interval radius</span>
                        <strong>±{result.interval_radius} min</strong>
                      </div>

                      <button
                        className="secondary-button"
                        onClick={() => {
                          setResult(null);
                          setCostPrediction(null);
                          setOptimization(null);
                        }}
                      >
                        Clear result
                      </button>
                    </div>
                  )}
                </div>

                <div className="content-card insight-card">
                  <div className="insight-icon">
                    <Sparkles size={18} />
                  </div>
                  <div>
                    <strong>Next step: cost optimization</strong>
                    <p>
                      After generating a delivery prediction, open Cost
                      Optimization to compare operating cost scenarios
                      for this order.
                    </p>
                    <button
                      className="refresh-link"
                      onClick={() => setPage("Cost Optimization")}
                    >
                      Open cost optimization <ArrowRight size={13} />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* =================================================
            COST OPTIMIZATION PAGE
        ================================================= */}

        {page === "Cost Optimization" && (
          <section className="page-content">
            <div className="page-title-row">
              <div>
                <div className="eyebrow">
                  <TrendingUp size={14} /> COST INTELLIGENCE ENGINE
                </div>
                <h1>Cost optimization</h1>
                <p className="subtitle">
                  Predict operating expenses and compare delivery batch scenarios.
                </p>
              </div>

              <div className="live-indicator">
                <span className="pulse-dot" />
                {health?.delivery_cost_model_found ? "Cost model ready" : "Cost model unavailable"}
              </div>
            </div>

            <div className="metric-grid">
              <div className="metric-card">
                <div className="metric-top">
                  <span>Cost model</span>
                  <div className="metric-icon green">
                    <Database size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {health?.delivery_cost_model_found ? "Online" : "Offline"}
                </div>
                <div className="metric-foot">Random Forest Regressor</div>
              </div>

              <div className="metric-card">
                <div className="metric-top">
                  <span>Predicted operating cost</span>
                  <div className="metric-icon blue">
                    <IndianRupee size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {costPrediction
                    ? money(costPrediction.estimated_operating_cost_inr)
                    : "—"}
                </div>
                <div className="metric-foot">Current cost scenario</div>
              </div>

              <div className="metric-card">
                <div className="metric-top">
                  <span>Potential savings</span>
                  <div className="metric-icon purple">
                    <ArrowDownRight size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {selectedOption
                    ? money(selectedOption.estimated_savings_inr)
                    : "—"}
                </div>
                <div className="metric-foot">Compared with batch size 1</div>
              </div>

              <div className="metric-card">
                <div className="metric-top">
                  <span>Deadline status</span>
                  <div className="metric-icon orange">
                    <Target size={19} />
                  </div>
                </div>
                <div className="metric-value">
                  {optimization
                    ? optimization.recommendation_status === "NO_FEASIBLE_OPTION"
                      ? "No feasible option"
                      : optimization.recommendation_status === "BASELINE_ONLY"
                        ? "Baseline only"
                        : "Feasible"
                    : result
                      ? "Prediction ready"
                      : "Not checked"}
                </div>
                <div className="metric-foot">Based on upper time estimate</div>
              </div>
            </div>

            <div className="content-card cost-input-card">
              <div className="card-heading">
                <div>
                  <h3>Cost estimation inputs</h3>
                  <p>
                    Shared order details come from the Delivery Prediction page.
                    Adjust the additional route details below.
                  </p>
                </div>
                <Wallet size={20} />
              </div>

              <div className="cost-shared-details">
                <div>
                  <span>Delivery distance</span>
                  <strong>{form.distance_km} km</strong>
                </div>
                <div>
                  <span>Preparation time</span>
                  <strong>{form.preparation_time} min</strong>
                </div>
                <div>
                  <span>Rider distance</span>
                  <strong>{form.rider_distance} km</strong>
                </div>
                <div>
                  <span>Traffic</span>
                  <strong>{form.traffic}</strong>
                </div>
                <div>
                  <span>Weather</span>
                  <strong>{form.weather}</strong>
                </div>
                <div>
                  <span>Rider availability</span>
                  <strong>{form.rider_availability}</strong>
                </div>
              </div>

              <div className="form-section-title">
                <MapPin size={15} /> ROUTE AND BATCH DETAILS
              </div>

              <div className="form-grid">
                <Field
                  label="Estimated travel time (min)"
                  name="estimated_travel_time"
                  type="number"
                  min="0"
                  step="0.1"
                  value={costForm.estimated_travel_time}
                  onChange={updateCost}
                />

                <Field
                  label="Route distance (km)"
                  name="route_distance"
                  type="number"
                  min="0"
                  step="0.1"
                  value={costForm.route_distance}
                  onChange={updateCost}
                />

                <SelectField
                  label="Batch size"
                  name="batch_size"
                  value={String(costForm.batch_size)}
                  onChange={updateCost}
                  options={["1", "2", "3"]}
                />
              </div>

              <div className="cost-action-buttons">
                <button
                  className="primary-button"
                  onClick={submitCostPrediction}
                  disabled={costLoading || !health?.delivery_cost_model_found}
                >
                  {costLoading ? (
                    <>
                      <RefreshCw className="spin" size={17} />
                      Predicting cost...
                    </>
                  ) : (
                    <>
                      <IndianRupee size={17} />
                      Predict delivery cost
                    </>
                  )}
                </button>

                <button
                  className="secondary-button"
                  onClick={submitOptimization}
                  disabled={
                    optimizationLoading ||
                    !health?.delivery_cost_model_found
                  }
                >
                  {optimizationLoading ? (
                    <>
                      <RefreshCw className="spin" size={16} />
                      Optimizing...
                    </>
                  ) : (
                    <>
                      <TrendingUp size={16} />
                      Optimize delivery cost
                    </>
                  )}
                </button>
              </div>

              {!result && (
                <div className="model-note">
                  <AlertTriangle size={15} />
                  To run deadline-aware optimization, first generate a fresh
                  delivery time prediction from the Delivery Prediction page.
                  Cost prediction can be run independently.
                </div>
              )}

              {costError && (
                <div className="error-message">
                  <AlertTriangle size={17} />
                  {costError}
                </div>
              )}
            </div>

            {costPrediction && (
              <div className="content-card cost-result-card">
                <div className="card-heading">
                  <div>
                    <h3>Cost prediction result</h3>
                    <p>Output from your trained cost model</p>
                  </div>
                  <IndianRupee size={20} />
                </div>

                <div className="cost-highlight">
                  <span>Estimated operating cost</span>
                  <strong>
                    {money(costPrediction.estimated_operating_cost_inr)}
                  </strong>
                  <small>
                    Batch size: {costPrediction.batch_size} · Currency: INR
                  </small>
                </div>
              </div>
            )}

            {/* OPTIMIZATION RESULTS */}

            {optimization && (
              <>
                <div className="section-heading">
                  <div>
                    <h3>Optimization results</h3>
                    <p>Comparison of predicted operating costs</p>
                  </div>
                  <span className="updated-label">
                    <span className="pulse-dot" /> MODEL RESULTS
                  </span>
                </div>

                {selectedOption ? (
                  <div className="content-card recommendation-card">
                    <div className="recommendation-top">
                      <div className="recommendation-icon">
                        <CheckCircle2 size={23} />
                      </div>
                      <div>
                        <span>
                          {optimization.recommendation_status === "BASELINE_ONLY"
                            ? "SUPPORTED BASELINE"
                            : "RECOMMENDED SCENARIO"}
                        </span>
                        <h3>{selectedOption.option}</h3>
                      </div>
                    </div>

                    <div className="recommendation-values">
                      <div>
                        <span>Estimated operating cost</span>
                        <strong>{money(selectedOption.estimated_cost_inr)}</strong>
                      </div>
                      <div>
                        <span>Potential savings</span>
                        <strong>{money(selectedOption.estimated_savings_inr)}</strong>
                      </div>
                      <div>
                        <span>Savings percentage</span>
                        <strong>{selectedOption.estimated_savings_percent}%</strong>
                      </div>
                    </div>

                    <p>{optimization.explanation}</p>
                  </div>
                ) : (
                  <div className="content-card">
                    <div className="error-message">
                      <AlertTriangle size={17} />
                      No compared scenario satisfies the customer's deadline.
                    </div>
                    <p className="model-note">{optimization.explanation}</p>
                  </div>
                )}

                <div className="cost-scenario-grid">
                  {optimization.scenarios.map((scenario) => {
                    const isSelected =
                      selectedOption?.batch_size === scenario.batch_size;

                    const evidence = {
                      SUPPORTED_BASELINE: {
                        label: "SUPPORTED BASELINE",
                        color: "#34d399",
                        background: "rgba(52, 211, 153, 0.12)"
                      },
                      LIMITED_EVIDENCE: {
                        label: "LIMITED EVIDENCE",
                        color: "#fbbf24",
                        background: "rgba(251, 191, 36, 0.12)"
                      },
                      UNSUPPORTED_BY_DATA: {
                        label: "UNSUPPORTED BY DATA",
                        color: "#fb7185",
                        background: "rgba(251, 113, 133, 0.12)"
                      }
                    };

                    const status =
                      evidence[scenario.validation_status] || {
                        label: scenario.validation_status || "NOT SPECIFIED",
                        color: "#94a3b8",
                        background: "rgba(148, 163, 184, 0.12)"
                      };

                    return (
                      <div
                        className={`content-card scenario-card ${
                          isSelected ? "scenario-selected" : ""
                        }`}
                        key={scenario.batch_size}
                      >
                        <div className="scenario-top">
                          <div>
                            <span>DELIVERY OPTION</span>
                            <h3>{scenario.option}</h3>
                          </div>

                          {isSelected && (
                            <span className="selected-model">Baseline</span>
                          )}
                        </div>

                        <div
                          style={{
                            display: "inline-flex",
                            alignItems: "center",
                            padding: "6px 9px",
                            marginTop: "14px",
                            marginBottom: "8px",
                            borderRadius: "7px",
                            color: status.color,
                            background: status.background,
                            fontSize: "10px",
                            fontWeight: 800,
                            letterSpacing: "0.7px",
                            lineHeight: 1.4,
                            maxWidth: "100%"
                          }}
                        >
                          {status.label}
                        </div>

                        <div className="scenario-cost">
                          {money(scenario.estimated_cost_inr)}
                        </div>

                        <div className="scenario-detail">
                          <span>Estimated delivery</span>
                          <strong>{scenario.estimated_delivery_time_min} min</strong>
                        </div>

                        <div className="scenario-detail">
                          <span>Upper time estimate</span>
                          <strong>{scenario.upper_delivery_estimate_min} min</strong>
                        </div>

                        <div className="scenario-detail">
                          <span>Potential savings</span>
                          <strong>{money(scenario.estimated_savings_inr)}</strong>
                        </div>

                        <div
                          className="scenario-detail"
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            gap: "8px"
                          }}
                        >
                          <span style={{ flex: 1, minWidth: 0 }}>
                            Deadline check
                          </span>
                          <strong
                            className={
                              scenario.meets_deadline
                                ? "status-good"
                                : "status-bad"
                            }
                            style={{
                              flexShrink: 0,
                              whiteSpace: "nowrap",
                              fontSize: "11px"
                            }}
                          >
                            {scenario.meets_deadline
                              ? "Meets deadline"
                              : "Deadline risk"}
                          </strong>
                        </div>

                        <div className="scenario-detail">
                          <span>Recommendation eligibility</span>
                          <strong
                            className={
                              scenario.optimization_eligible
                                ? "status-good"
                                : "status-bad"
                            }
                          >
                            {scenario.optimization_eligible
                              ? "Eligible"
                              : "Not eligible"}
                          </strong>
                        </div>

                        <p
                          className="model-note"
                          style={{
                            marginTop: "14px",
                            fontSize: "12px",
                            lineHeight: 1.6
                          }}
                        >
                          {scenario.evidence_note}
                        </p>
                      </div>
                    );
                  })}
                </div>

                <div className="content-card">
                  <div className="card-heading">
                    <div>
                      <h3>Optimization notes</h3>
                      <p>How to interpret these scenarios</p>
                    </div>
                    <CircleHelp size={19} />
                  </div>

                  <p className="model-note">
                    {optimization.comparison_note}
                  </p>

                  <p className="model-note">
                    Delivery time is held constant across batch scenarios
                    because the current model predicts cost, not batch-dependent
                    delivery time. Actual batch availability and route
                    compatibility must be checked before dispatch.
                  </p>
                </div>
              </>
            )}

            {/* COST ANALYTICS */}

            <div className="content-card cost-analytics-card">
              <div className="card-heading">
                <div>
                  <h3>Cost model performance</h3>
                  <p>Evaluation report from the held-out test dataset</p>
                </div>
                <BarChart3 size={19} />
              </div>

              {costAnalyticsLoading && !costAnalytics && (
                <p className="model-note">Loading cost model report...</p>
              )}

              {costAnalyticsError && (
                <div className="error-message">
                  <AlertTriangle size={17} />
                  {costAnalyticsError}
                  <button
                    className="refresh-link"
                    onClick={loadCostAnalytics}
                  >
                    <RefreshCw size={13} /> Retry
                  </button>
                </div>
              )}

              {costAnalytics && (
                <>
                  <div className="metric-grid">
                    <div className="metric-card">
                      <div className="metric-top">
                        <span>Test MAE</span>
                        <div className="metric-icon blue">
                          <IndianRupee size={19} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {money(costAnalytics.test_results.MAE_INR)}
                      </div>
                      <div className="metric-foot">Mean absolute error</div>
                    </div>

                    <div className="metric-card">
                      <div className="metric-top">
                        <span>Test RMSE</span>
                        <div className="metric-icon purple">
                          <Activity size={19} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {money(costAnalytics.test_results.RMSE_INR)}
                      </div>
                      <div className="metric-foot">Root mean squared error</div>
                    </div>

                    <div className="metric-card">
                      <div className="metric-top">
                        <span>Test R²</span>
                        <div className="metric-icon green">
                          <TrendingUp size={19} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {(costAnalytics.test_results.R2 * 100).toFixed(2)}%
                      </div>
                      <div className="metric-foot">Coefficient of determination</div>
                    </div>

                    <div className="metric-card">
                      <div className="metric-top">
                        <span>Test records</span>
                        <div className="metric-icon orange">
                          <Database size={19} />
                        </div>
                      </div>
                      <div className="metric-value">
                        {costAnalytics.split.testing}
                      </div>
                      <div className="metric-foot">Held-out records</div>
                    </div>
                  </div>

                  <p className="model-note">
                    The reported metrics describe performance on this dataset's
                    test split. They do not guarantee the same performance on
                    real-world delivery operations.
                  </p>
                </>
              )}

              <button
                className="secondary-button"
                onClick={loadCostAnalytics}
              >
                <RefreshCw size={15} /> Refresh cost analytics
              </button>
            </div>
          </section>
        )}

        {/* =================================================
            MODEL ANALYTICS PAGE
        ================================================= */}

        {page === "Model Analytics" && (
          <section className="page-content">
            <div className="page-title-row">
              <div>
                <div className="eyebrow">
                  <BarChart3 size={14} /> MODEL PERFORMANCE
                </div>
                <h1>Model analytics</h1>
                <p className="subtitle">
                  Actual training and testing results from your ML pipeline.
                </p>
              </div>

              <div className="live-indicator">
                <span className="pulse-dot" />
                {analytics ? "REPORT CONNECTED" : "REPORT STATUS"}
              </div>
            </div>

            {analyticsError && (
              <div className="error-message">
                <AlertTriangle size={17} />
                {analyticsError}
                <button className="refresh-link" onClick={loadAnalytics}>
                  <RefreshCw size={13} /> Retry
                </button>
              </div>
            )}

            {analyticsLoading && !analytics && (
              <div className="content-card">
                Loading model evaluation report...
              </div>
            )}

            {analytics && (
              <>
                <div className="metric-grid">
                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Test MAE</span>
                      <div className="metric-icon blue">
                        <Clock3 size={19} />
                      </div>
                    </div>
                    <div className="metric-value">
                      {formatMetric(analytics.test_results.MAE)} min
                    </div>
                    <div className="metric-foot">Mean absolute error</div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Test RMSE</span>
                      <div className="metric-icon purple">
                        <Activity size={19} />
                      </div>
                    </div>
                    <div className="metric-value">
                      {formatMetric(analytics.test_results.RMSE)} min
                    </div>
                    <div className="metric-foot">Root mean squared error</div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Test R²</span>
                      <div className="metric-icon green">
                        <TrendingUp size={19} />
                      </div>
                    </div>
                    <div className="metric-value">
                      {(analytics.test_results.R2 * 100).toFixed(2)}%
                    </div>
                    <div className="metric-foot">
                      Coefficient of determination
                    </div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Interval coverage</span>
                      <div className="metric-icon orange">
                        <ShieldCheck size={19} />
                      </div>
                    </div>
                    <div className="metric-value">
                      {(analytics.prediction_interval.observed_test_coverage * 100).toFixed(2)}%
                    </div>
                    <div className="metric-foot">Observed test coverage</div>
                  </div>
                </div>

                <div className="lower-grid">
                  <div className="content-card">
                    <div className="card-heading">
                      <div>
                        <h3>Validation model comparison</h3>
                        <p>Linear Regression vs Random Forest</p>
                      </div>
                      <BarChart3 size={19} />
                    </div>

                    {Object.entries(analytics.validation_results).map(
                      ([name, metrics]) => (
                        <div className="comparison-row" key={name}>
                          <div className="comparison-title">
                            <strong>{name}</strong>
                            {name === analytics.selected_model && (
                              <span className="selected-model">
                                Selected model
                              </span>
                            )}
                          </div>

                          <div className="comparison-metrics">
                            <span>MAE: {formatMetric(metrics.MAE)}</span>
                            <span>RMSE: {formatMetric(metrics.RMSE)}</span>
                            <span>R²: {(metrics.R2 * 100).toFixed(2)}%</span>
                          </div>
                        </div>
                      )
                    )}

                    <div className="model-note">
                      The selected model is the model recorded by your training pipeline.
                    </div>
                  </div>

                  <div className="content-card">
                    <div className="card-heading">
                      <div>
                        <h3>Dataset distribution</h3>
                        <p>
                          {Number(analytics.records).toLocaleString()} total records
                        </p>
                      </div>
                      <Database size={19} />
                    </div>

                    {Object.entries(analytics.split).map(
                      ([name, count]) => (
                        <div className="split-row" key={name}>
                          <div className="split-label">
                            <span>{name}</span>
                            <strong>{count}</strong>
                          </div>

                          <div className="split-track">
                            <div
                              className="split-fill"
                              style={{
                                width: `${(count / analytics.records) * 100}%`
                              }}
                            />
                          </div>
                        </div>
                      )
                    )}
                  </div>
                </div>

                <div className="content-card interval-card">
                  <div className="card-heading">
                    <div>
                      <h3>Prediction interval calibration</h3>
                      <p>Uncertainty estimation on held-out test data</p>
                    </div>
                    <ShieldCheck size={19} />
                  </div>

                  <div className="interval-grid">
                    <div>
                      <span>Nominal confidence level</span>
                      <strong>
                        {(analytics.prediction_interval.nominal_level * 100).toFixed(0)}%
                      </strong>
                    </div>

                    <div>
                      <span>Observed test coverage</span>
                      <strong>
                        {(analytics.prediction_interval.observed_test_coverage * 100).toFixed(2)}%
                      </strong>
                    </div>

                    <div>
                      <span>Interval radius</span>
                      <strong>
                        ±{formatMetric(analytics.prediction_interval.radius_minutes)} min
                      </strong>
                    </div>
                  </div>

                  <p className="model-note">
                    Observed coverage is the proportion of test outcomes
                    contained within the prediction intervals. It is not
                    the same as model accuracy.
                  </p>
                </div>
              </>
            )}

            {analytics && (
              <div className="analytics-refresh">
                <button className="secondary-button" onClick={loadAnalytics}>
                  <RefreshCw size={15} /> Refresh analytics
                </button>
              </div>
            )}
          </section>
        )}

        {/* =================================================
            ABOUT PROJECT PAGE
        ================================================= */}

        {page === "About Project" && (
          <section className="page-content">
            <div className="page-title-row">
              <div>
                <div className="eyebrow">
                  <CircleHelp size={14} /> PROJECT INFORMATION
                </div>
                <h1>About DeliveryIQ</h1>
                <p className="subtitle">
                  An ML-based delivery time estimation and cost optimization project.
                </p>
              </div>
            </div>

            <div className="about-hero content-card">
              <div className="about-logo">
                <Truck size={34} />
              </div>
              <div>
                <div className="eyebrow">
                  DELIVERY OPERATIONS ANALYTICS
                </div>
                <h2>Delivery Time & Cost Optimization</h2>
                <p>
                  DeliveryIQ uses machine learning to estimate delivery time
                  and operating costs based on order, route, traffic, weather
                  and rider-related features. It assesses deadline risk and
                  compares hypothetical delivery batch scenarios to support
                  cost-efficient decisions.
                </p>
              </div>
            </div>

            <div className="lower-grid">
              <div className="content-card">
                <div className="card-heading">
                  <div>
                    <h3>Technology stack</h3>
                    <p>Application components</p>
                  </div>
                  <Zap size={18} />
                </div>

                <div className="tech-list">
                  <Tech name="Python" detail="ML prediction engine" />
                  <Tech name="Scikit-learn" detail="Regression pipelines" />
                  <Tech name="FastAPI" detail="Backend API service" />
                  <Tech name="React + Vite" detail="Frontend dashboard" />
                  <Tech name="Axios" detail="Frontend API communication" />
                </div>
              </div>

              <div className="content-card">
                <div className="card-heading">
                  <div>
                    <h3>Project capabilities</h3>
                    <p>Current application scope</p>
                  </div>
                  <ShieldCheck size={18} />
                </div>

                <div className="capability-list">
                  <p><CheckCircle2 size={17} /> Trained delivery time model</p>
                  <p><CheckCircle2 size={17} /> Trained delivery cost model</p>
                  <p><CheckCircle2 size={17} /> Prediction interval and deadline risk</p>
                  <p><CheckCircle2 size={17} /> Cost scenario comparison</p>
                  <p><CheckCircle2 size={17} /> Evidence-aware batch assessment</p>
                </div>
              </div>
            </div>
          </section>
        )}

        <footer className="main-footer">
          <span>
            DELIVERYIQ <span className="footer-separator">•</span> DELIVERY
            INTELLIGENCE PLATFORM
          </span>
          <span>Powered by machine learning</span>
        </footer>
      </main>
    </div>
  );
}

// --------------------------------------------------
// REUSABLE FORM COMPONENTS
// --------------------------------------------------

function Field({
  label,
  name,
  value,
  onChange,
  type = "text",
  ...props
}) {
  return (
    <label className="field">
      <span>{label}</span>
      <input
        name={name}
        type={type}
        value={value}
        onChange={onChange}
        required
        {...props}
      />
    </label>
  );
}

function SelectField({ label, name, value, onChange, options }) {
  return (
    <label className="field">
      <span>{label}</span>
      <select name={name} value={value} onChange={onChange}>
        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </label>
  );
}

function Tech({ name, detail }) {
  return (
    <div className="tech-item">
      <span>{name}</span>
      <small>{detail}</small>
    </div>
  );
}

export default App;
