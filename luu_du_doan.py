
import sys
import json
import base64
import database

data = json.loads(
    base64.b64decode(sys.argv[1]).decode("utf-8")
)

prediction_id = database.save_prediction(
    predicted_label=data["predicted_label"],
    features=data["features"],
    ssid=data["ssid"],
    bssid=data["bssid"],
    model_version="DecisionTree-v1",
    explanation="Du doan tu mo hinh Python"
)

print(prediction_id)
