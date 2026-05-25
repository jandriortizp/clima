import unittest

from app import create_app, derive_epoca


class FakePredictor:
    is_ready = True

    def predict(self, features):
        return {
            "raw_class": "parcialmente_nublado",
            "probabilities": {
                "soleado": 0.15,
                "parcialmente_nublado": 0.75,
                "lluvioso": 0.10,
            },
        }


class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.client = create_app(
            predictor=FakePredictor(), start_predictor=False
        ).test_client()

    def test_epoca_matches_training_file(self):
        self.assertEqual(derive_epoca(1), "seca")
        self.assertEqual(derive_epoca(4), "transicion")
        self.assertEqual(derive_epoca(8), "humeda")
        self.assertEqual(derive_epoca(12), "seca")

    def test_predicts_for_a_daily_record_and_calculates_date_features(self):
        response = self.client.post(
            "/api/predict",
            json={
                "fecha": "2026-06-15",
                "tavg": 28.0,
                "tmin": 25.0,
                "tmax": 32.0,
                "wspd": 12.3,
                "pres": 1008.2,
            },
        )
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["features"]["mes"], 6)
        self.assertEqual(body["features"]["epoca"], "humeda")
        self.assertEqual(body["prediction"]["label"], "Lluvia ligera")

    def test_rejects_inconsistent_temperatures(self):
        response = self.client.post(
            "/api/predict",
            json={
                "fecha": "2026-06-15",
                "tavg": 33.0,
                "tmin": 25.0,
                "tmax": 30.0,
                "wspd": 12.3,
                "pres": 1008.2,
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("minima <= promedio <= maxima", response.get_json()["error"])


if __name__ == "__main__":
    unittest.main()
