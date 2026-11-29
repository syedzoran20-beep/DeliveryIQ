
import os
import sys
import json
import joblib
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")

TIME_MODEL_PATH = os.path.join(
    BASE_DIR, "models", "delivery_time_model.joblib"
)

COST_MODEL_PATH = os.path.join(
    BASE_DIR, "models", "delivery_cost_model.joblib"
)

TIME_REPORT_PATH = os.path.join(
    BASE_DIR, "reports", "model_results.json"
)

COST_REPORT_PATH = os.path.join(
    BASE_DIR, "reports", "cost_model_results.json"
)

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from predict import prepare_order, predict_delivery


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="DeliveryIQ API",
    description="ML-powered delivery time prediction and cost analysis API",
    version="2.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# DELIVERY TIME REQUEST
# --------------------------------------------------

class DeliveryRequest(BaseModel):

    order_date: str
    order_time: str

    restaurant_area: str = Field(min_length=1)
    customer_area: str = Field(min_length=1)

    distance_km: float = Field(gt=0, le=100)
    preparation_time: float = Field(ge=0, le=300)

    traffic: str = Field(min_length=1)
    weather: str = Field(min_length=1)

    restaurant_latitude: float = Field(ge=-90, le=90)
    restaurant_longitude: float = Field(ge=-180, le=180)

    customer_latitude: float = Field(ge=-90, le=90)
    customer_longitude: float = Field(ge=-180, le=180)

    rider_distance: float = Field(ge=0, le=100)
    rider_availability: str = Field(min_length=1)

    customer_deadline: float = Field(gt=0, le=600)


# --------------------------------------------------
# DELIVERY COST REQUEST
# --------------------------------------------------

class CostRequest(BaseModel):

    distance_km: float = Field(gt=0, le=100)
    preparation_time: float = Field(ge=0, le=300)

    rider_distance: float = Field(ge=0, le=100)
    estimated_travel_time: float = Field(ge=0, le=600)
    route_distance: float = Field(ge=0, le=200)

    traffic: str = Field(min_length=1)
    weather: str = Field(min_length=1)
    rider_availability: str = Field(min_length=1)

    batch_size: int = Field(default=1, ge=1, le=10)


# --------------------------------------------------
# COST OPTIMIZATION REQUEST
# --------------------------------------------------

class CostOptimizationRequest(CostRequest):

    predicted_delivery_time: float = Field(ge=0, le=600)
    upper_prediction: float = Field(ge=0, le=600)
    customer_deadline: float = Field(gt=0, le=600)


# --------------------------------------------------
# MODEL LOADING
# --------------------------------------------------

def load_cost_model():

    if not os.path.exists(COST_MODEL_PATH):

        raise HTTPException(
            status_code=503,
            detail="Cost model not found. Train it using src/train_cost_model.py."
        )

    try:

        saved_data = joblib.load(COST_MODEL_PATH)

        return saved_data["model"]

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Could not load cost model: {str(error)}"
        )


# --------------------------------------------------
# COST FEATURE PREPARATION
# --------------------------------------------------

def prepare_cost_features(request, batch_size=None):

    selected_batch_size = (
        batch_size if batch_size is not None
        else request.batch_size
    )

    return {
        "Distance_KM": float(request.distance_km),
        "Food_Preparation_Time_Min": float(request.preparation_time),
        "Rider_To_Restaurant_Distance_KM": float(request.rider_distance),
        "Estimated_Travel_Time_Min": float(request.estimated_travel_time),
        "Route_Distance_KM": float(request.route_distance),
        "Batch_Size": int(selected_batch_size),
        "Traffic_Level": request.traffic,
        "Weather": request.weather,
        "Rider_Availability_At_Assignment": request.rider_availability
    }


# --------------------------------------------------
# COST PREDICTION HELPER
# --------------------------------------------------

def estimate_cost(model, features):

    predicted_cost = float(model.predict([features])[0])

    return round(max(0.0, predicted_cost), 2)


# --------------------------------------------------
# GENERAL ROUTES
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "DeliveryIQ API is running",
        "version": "2.1.0",
        "docs": "/docs"
    }


@app.get("/api/health")
def health():

    return {
        "status": "online",
        "delivery_time_model_found": os.path.exists(TIME_MODEL_PATH),
        "delivery_cost_model_found": os.path.exists(COST_MODEL_PATH),
        "time_model_path": TIME_MODEL_PATH,
        "cost_model_path": COST_MODEL_PATH
    }


# --------------------------------------------------
# DELIVERY TIME PREDICTION
# --------------------------------------------------

@app.post("/api/predict")
def predict(request: DeliveryRequest):

    if not os.path.exists(TIME_MODEL_PATH):

        raise HTTPException(
            status_code=503,
            detail="Trained delivery time model not found."
        )

    try:

        datetime.strptime(
            f"{request.order_date} {request.order_time}",
            "%Y-%m-%d %H:%M"
        )

        features = prepare_order(
            order_date=request.order_date,
            order_time=request.order_time,
            restaurant_area=request.restaurant_area,
            customer_area=request.customer_area,
            distance_km=request.distance_km,
            preparation_time=request.preparation_time,
            traffic=request.traffic,
            weather=request.weather,
            restaurant_latitude=request.restaurant_latitude,
            restaurant_longitude=request.restaurant_longitude,
            customer_latitude=request.customer_latitude,
            customer_longitude=request.customer_longitude,
            rider_distance=request.rider_distance,
            rider_availability=request.rider_availability
        )

        result = predict_delivery(
            features,
            customer_deadline=request.customer_deadline
        )

        return {
            "success": True,
            "prediction": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=f"Invalid input: {str(error)}"
        )

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )


# --------------------------------------------------
# DELIVERY COST PREDICTION
# --------------------------------------------------

@app.post("/api/cost/predict")
def predict_cost(request: CostRequest):

    model = load_cost_model()

    try:

        features = prepare_cost_features(request)

        predicted_cost = estimate_cost(model, features)

        return {
            "success": True,
            "cost_prediction": {
                "estimated_operating_cost_inr": predicted_cost,
                "batch_size": request.batch_size,
                "currency": "INR",
                "model": "Random Forest Regressor",
                "note": (
                    "Cost estimate is primarily driven by route distance "
                    "in the current training dataset."
                )
            }
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Cost prediction failed: {str(error)}"
        )


# --------------------------------------------------
# DELIVERY COST OPTIMIZATION
# --------------------------------------------------

@app.post("/api/cost/optimize")
def optimize_cost(request: CostOptimizationRequest):

    model = load_cost_model()

    try:

        scenarios = []

        # Evaluate the existing model for all three scenarios.
        for batch_size in [1, 2, 3]:

            features = prepare_cost_features(
                request,
                batch_size=batch_size
            )

            estimated_cost = estimate_cost(model, features)

            if batch_size == 1:

                validation_status = "SUPPORTED_BASELINE"
                evidence_note = (
                    "Batch size 1 has the strongest representation "
                    "in the available dataset."
                )

                optimization_eligible = True

            elif batch_size == 2:

                validation_status = "LIMITED_EVIDENCE"
                evidence_note = (
                    "Only 22 records represent batch size 2. "
                    "Cost savings have not been validated."
                )

                optimization_eligible = False

            else:

                validation_status = "UNSUPPORTED_BY_DATA"
                evidence_note = (
                    "No batch size 3 training records are available. "
                    "This prediction is an unsupported extrapolation."
                )

                optimization_eligible = False

            scenarios.append({

                "option": f"Batch Size {batch_size}",

                "batch_size": batch_size,

                "estimated_cost_inr": estimated_cost,

                "estimated_delivery_time_min": round(
                    request.predicted_delivery_time, 2
                ),

                "upper_delivery_estimate_min": round(
                    request.upper_prediction, 2
                ),

                "meets_deadline": (
                    request.upper_prediction <= request.customer_deadline
                ),

                "validation_status": validation_status,

                "evidence_note": evidence_note,

                "optimization_eligible": optimization_eligible,

                "estimated_savings_inr": 0.0,

                "estimated_savings_percent": 0.0

            })

        # --------------------------------------------------
        # BASELINE COMPARISON
        # --------------------------------------------------

        baseline_cost = scenarios[0]["estimated_cost_inr"]

        for scenario in scenarios:

            # Savings are not claimed unless a scenario has
            # a separately validated cost estimate.
            scenario["estimated_savings_inr"] = 0.0

            scenario["estimated_savings_percent"] = 0.0

        # --------------------------------------------------
        # DEADLINE CHECK
        # --------------------------------------------------

        baseline = scenarios[0]

        if baseline["meets_deadline"]:

            recommended = baseline

            recommendation_status = "BASELINE_ONLY"

            explanation = (
                "The single-order baseline meets the customer's deadline. "
                "The current cost model does not learn a reliable batch-size "
                "cost difference, so larger batches cannot be recommended "
                "as cost-saving options."
            )

        else:

            recommended = None

            recommendation_status = "NO_FEASIBLE_OPTION"

            explanation = (
                "The predicted upper delivery time exceeds the customer's "
                "deadline. The current model cannot establish a validated "
                "alternative batch scenario."
            )

        # --------------------------------------------------
        # RESPONSE
        # --------------------------------------------------

        return {

            "success": True,

            "optimization": {

                "currency": "INR",

                "customer_deadline_min": request.customer_deadline,

                "predicted_delivery_time_min": request.predicted_delivery_time,

                "upper_delivery_estimate_min": request.upper_prediction,

                "scenarios": scenarios,

                "recommended_option": recommended,

                "recommendation_status": recommendation_status,

                "explanation": explanation,

                "comparison_note": (
                    "The current cost model is dominated by route distance. "
                    "Changing batch size, traffic or weather does not "
                    "meaningfully change its prediction. Batch size 1 is "
                    "used as the baseline. Batch size 2 has limited evidence, "
                    "and batch size 3 is unsupported by the training data. "
                    "No unvalidated batching savings are claimed. Actual "
                    "batch optimization requires compatible delivery routes "
                    "and additional real batch data."
                )

            }

        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Cost optimization failed: {str(error)}"
        )


# --------------------------------------------------
# DELIVERY TIME MODEL ANALYTICS
# --------------------------------------------------

@app.get("/api/analytics")
def get_analytics():

    if not os.path.exists(TIME_REPORT_PATH):

        raise HTTPException(
            status_code=404,
            detail="Delivery time model report not found."
        )

    try:

        with open(TIME_REPORT_PATH, "r", encoding="utf-8") as file:

            report = json.load(file)

        return {
            "success": True,
            "analytics": report
        }

    except json.JSONDecodeError:

        raise HTTPException(
            status_code=500,
            detail="Delivery time report contains invalid JSON."
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Could not load analytics: {str(error)}"
        )


# --------------------------------------------------
# DELIVERY COST MODEL ANALYTICS
# --------------------------------------------------

@app.get("/api/cost/analytics")
def get_cost_analytics():

    if not os.path.exists(COST_REPORT_PATH):

        raise HTTPException(
            status_code=404,
            detail="Delivery cost model report not found."
        )

    try:

        with open(COST_REPORT_PATH, "r", encoding="utf-8") as file:

            report = json.load(file)

        return {
            "success": True,
            "analytics": report
        }

    except json.JSONDecodeError:

        raise HTTPException(
            status_code=500,
            detail="Cost report contains invalid JSON."
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Could not load cost analytics: {str(error)}"
        )
