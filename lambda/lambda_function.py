import uuid
from datetime import datetime, timezone

VERSION = "0.1.0"
ENDPOINT_ID = "regza-55z700x"
DEVICE_NAME = "レグザテスト"


def make_header(namespace, name):
    return {"namespace": namespace, "name": name, "messageId": str(uuid.uuid4()), "payloadVersion": "3"}


def lambda_handler(event, context):
    directive = event["directive"]
    header = directive["header"]
    namespace = header["namespace"]
    name = header["name"]
    print(f"v{VERSION}: {namespace}.{name}")
    if namespace == "Alexa.Discovery" and name == "Discover":
        return {"event": {"header": make_header("Alexa.Discovery", "Discover.Response"), "payload": {"endpoints": [{
            "endpointId": ENDPOINT_ID, "manufacturerName": "REGZA", "friendlyName": DEVICE_NAME,
            "description": "REGZA API Controller", "displayCategories": ["TV"], "cookie": {},
            "capabilities": [
                {"type": "AlexaInterface", "interface": "Alexa", "version": "3"},
                {"type": "AlexaInterface", "interface": "Alexa.PowerController", "version": "3", "properties": {
                    "supported": [{"name": "powerState"}], "proactivelyReported": False, "retrievable": False}}
            ]}]}}}
    if namespace == "Alexa.PowerController" and name in ("TurnOn", "TurnOff"):
        state = "ON" if name == "TurnOn" else "OFF"
        print(f"[SIMULATION] REGZA Power {state}")
        response_header = make_header("Alexa", "Response")
        response_header["correlationToken"] = header["correlationToken"]
        return {"context": {"properties": [{"namespace": "Alexa.PowerController", "name": "powerState", "value": state,
                    "timeOfSample": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "uncertaintyInMilliseconds": 0}]},
                "event": {"header": response_header, "endpoint": {"endpointId": directive["endpoint"]["endpointId"]}, "payload": {}}}
    error_header = make_header("Alexa", "ErrorResponse")
    if "correlationToken" in header:
        error_header["correlationToken"] = header["correlationToken"]
    error = {"header": error_header, "payload": {"type": "INVALID_DIRECTIVE", "message": "Unsupported directive"}}
    if "endpoint" in directive:
        error["endpoint"] = {"endpointId": directive["endpoint"]["endpointId"]}
    return {"event": error}
