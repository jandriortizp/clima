"""Web application for daily rainfall intensity prediction in Cartagena."""

from __future__ import annotations

import atexit
from datetime import date
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

from prediction_service import WekaModelClient, WekaPredictionError, WekaSetupError


BASE_DIR = Path(__file__).resolve().parent
DISPLAY_RESULTS = {
    "soleado": {
        "label": "Sin lluvia",
        "level": "none",
        "message": "El modelo estima ausencia de precipitacion para este dia.",
    },
    "parcialmente_nublado": {
        "label": "Lluvia ligera",
        "level": "light",
        "message": "El modelo estima precipitacion ligera para este dia.",
    },
    "lluvioso": {
        "label": "Lluvia fuerte",
        "level": "heavy",
        "message": "El modelo estima precipitacion considerable para este dia.",
    },
}


def derive_epoca(month: int) -> str:
    """Return the season label encoded in the training ARFF."""
    if month in (12, 1, 2):
        return "seca"
    if month in (3, 4, 11):
        return "transicion"
    return "humeda"


def parse_features(payload: dict[str, Any]) -> tuple[dict[str, float | int | str], str]:
    errors: list[str] = []
    raw_date = str(payload.get("fecha", "")).strip()
    try:
        selected_date = date.fromisoformat(raw_date)
    except ValueError:
        errors.append("Selecciona una fecha valida.")
        selected_date = date.today()

    bounds = {
        "tavg": ("Temperatura promedio", 15.0, 40.0),
        "tmin": ("Temperatura minima", 15.0, 35.0),
        "tmax": ("Temperatura maxima", 20.0, 45.0),
        "wspd": ("Velocidad del viento", 0.0, 100.0),
        "pres": ("Presion atmosferica", 970.0, 1040.0),
    }
    values: dict[str, float] = {}
    for field, (label, minimum, maximum) in bounds.items():
        try:
            value = float(payload.get(field, ""))
        except (TypeError, ValueError):
            errors.append(f"{label}: ingresa un numero valido.")
            continue
        if value < minimum or value > maximum:
            errors.append(f"{label}: debe estar entre {minimum:g} y {maximum:g}.")
        values[field] = value

    if all(key in values for key in ("tmin", "tavg", "tmax")):
        if not values["tmin"] <= values["tavg"] <= values["tmax"]:
            errors.append(
                "Las temperaturas deben cumplir minima <= promedio <= maxima."
            )
    if errors:
        raise ValueError(" ".join(errors))

    features: dict[str, float | int | str] = {
        **values,
        "mes": selected_date.month,
        "epoca": derive_epoca(selected_date.month),
    }
    return features, selected_date.isoformat()


def create_app(predictor: Any | None = None, start_predictor: bool = True) -> Flask:
    app = Flask(__name__)
    service = predictor or WekaModelClient(BASE_DIR)
    setup_error: str | None = None
    if predictor is None and start_predictor:
        try:
            service.start()
            atexit.register(service.close)
        except WekaSetupError as exc:
            setup_error = str(exc)
    app.config["PREDICTOR"] = service
    app.config["MODEL_SETUP_ERROR"] = setup_error

    @app.get("/")
    def index() -> str:
        return render_template(
            "index.html",
            model_ready=getattr(service, "is_ready", predictor is not None),
            setup_error=setup_error,
        )

    @app.get("/api/health")
    def health() -> tuple[Any, int]:
        ready = bool(getattr(service, "is_ready", predictor is not None))
        return jsonify({"ready": ready, "error": setup_error}), 200 if ready else 503

    @app.post("/api/predict")
    def predict() -> tuple[Any, int]:
        payload = request.get_json(silent=True) or {}
        try:
            features, selected_date = parse_features(payload)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        if setup_error:
            return jsonify({"error": setup_error}), 503
        try:
            prediction = service.predict(features)
        except WekaPredictionError as exc:
            return jsonify({"error": str(exc)}), 503

        raw_class = str(prediction["raw_class"])
        result = DISPLAY_RESULTS.get(raw_class)
        if result is None:
            return jsonify({"error": f"Clase desconocida devuelta por Weka: {raw_class}"}), 500
        return jsonify(
            {
                "fecha": selected_date,
                "features": features,
                "prediction": {
                    **result,
                    "weka_class": raw_class,
                    "probabilities": prediction["probabilities"],
                },
            }
        ), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
