import os
import json
import uuid
from datetime import datetime, timezone
from urllib.request import (
    Request,
    build_opener,
    HTTPRedirectHandler,
)
from urllib.error import HTTPError
from urllib.parse import urlencode

VERSION = "0.2.0"
ENDPOINT_ID = "regza-55z700x"
DEVICE_NAME = "テレビ"


class NoRedirectHandler(HTTPRedirectHandler):

    def redirect_request(
        self, req, fp, code, msg, headers, newurl
    ):
        return None


http_opener = build_opener(NoRedirectHandler())


def make_header(namespace, name):
    return {
        "namespace": namespace,
        "name": name,
        "messageId": str(uuid.uuid4()),
        "payloadVersion": "3"
    }


def verify_lwa_token(token):
    if not token:
        raise ValueError("Missing access token")

    url = (
        "https://api.amazon.com/auth/o2/tokeninfo?"
        + urlencode({"access_token": token})
    )

    with http_opener.open(url, timeout=2) as response:
        info = json.load(response)

    if info.get("aud") != os.environ["LWA_CLIENT_ID"]:
        raise ValueError("Invalid client ID")

    if int(info.get("exp", 0)) <= 0:
        raise ValueError("Expired access token")

    user_id = info.get("user_id")

    if not user_id:
        raise ValueError("Missing user ID")

    return user_id


def extract_access_token(directive):
    endpoint = directive.get("endpoint", {})
    payload = directive.get("payload", {})

    scope = (
        endpoint.get("scope")
        or payload.get("scope")
        or {}
    )

    return scope.get("token")



def make_error(directive, error_type, message):
    header = make_header("Alexa", "ErrorResponse")

    correlation_token = directive["header"].get(
        "correlationToken"
    )

    if correlation_token:
        header["correlationToken"] = correlation_token

    event = {
        "header": header,
        "payload": {
            "type": error_type,
            "message": message
        }
    }

    if "endpoint" in directive:
        event["endpoint"] = {
            "endpointId": directive["endpoint"]["endpointId"]
        }

    return {"event": event}


def send_regza_command(action):
    request = Request(
        os.environ["REGZA_GATEWAY_URL"],
        data=json.dumps({
            "action": action
        }).encode("utf-8"),
        headers={
            "Authorization": (
                "Bearer " + os.environ["REGZA_GATEWAY_TOKEN"]
            ),
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with http_opener.open(request, timeout=5) as response:
        result = json.load(response)

        return (
            response.status == 200
            and result.get("status") == "ok"
            and result.get("action") == action
        )


def lambda_handler(event, context):
    directive = event["directive"]
    header = directive["header"]

    namespace = header["namespace"]
    name = header["name"]

    # Log without exposing access tokens
    print(f"v{VERSION}: {namespace}.{name}")

    # Authentication and authorization
    token = extract_access_token(directive)

    try:
        user_id = verify_lwa_token(token)

    except ValueError:
        print("LWA authentication rejected")
        return make_error(
            directive,
            "INVALID_AUTHORIZATION_CREDENTIAL",
            "Invalid access token"
        )

    except HTTPError as exc:
        print(f"LWA HTTP error: {exc.code}")

        error_type = (
            "INVALID_AUTHORIZATION_CREDENTIAL"
            if exc.code in (400, 401)
            else "INTERNAL_ERROR"
        )

        return make_error(
            directive,
            error_type,
            "Token verification failed"
        )

    except Exception as exc:
        print(f"LWA error: {type(exc).__name__}")
        return make_error(
            directive,
            "INTERNAL_ERROR",
            "Token verification unavailable"
        )

    if user_id != os.environ.get("LWA_ALLOWED_USER_ID"):
        print("LWA authorization rejected")
        return make_error(
            directive,
            "INSUFFICIENT_PERMISSIONS",
            "User is not authorized"
        )

    print("LWA authentication and authorization OK")

    # Device discovery
    if namespace == "Alexa.Discovery" and name == "Discover":
        return {
            "event": {
                "header": make_header(
                    "Alexa.Discovery", "Discover.Response"
                ),
                "payload": {
                    "endpoints": [
                        {
                            "endpointId": ENDPOINT_ID,
                            "manufacturerName": "REGZA",
                            "friendlyName": DEVICE_NAME,
                            "description": "REGZA API Controller",
                            "displayCategories": ["TV"],
                            "cookie": {},
                            "capabilities": [
                                {
                                    "type": "AlexaInterface",
                                    "interface": "Alexa",
                                    "version": "3"
                                },
                                {
                                    "type": "AlexaInterface",
                                    "interface": "Alexa.PowerController",
                                    "version": "3",
                                    "properties": {
                                        "supported": [
                                            {"name": "powerState"}
                                        ],
                                        "proactivelyReported": False,
                                        "retrievable": False
                                    }
                                }
                            ]
                        }
                    ]
                }
            }
        }

    # Power control
    if namespace == "Alexa.PowerController":
        if name in ("TurnOn", "TurnOff"):
            state = "ON" if name == "TurnOn" else "OFF"


            if directive["endpoint"]["endpointId"] != ENDPOINT_ID:
                return make_error(
                    directive,
                    "NO_SUCH_ENDPOINT",
                    "Unknown endpoint"
                )

            action = (
                "power_on" if name == "TurnOn"
                else "power_off"
            )

            try:
                success = send_regza_command(action)

            except Exception as exc:
                print(
                    "Gateway error: "
                    f"{type(exc).__name__}"
                )
                success = False

            if not success:
                return make_error(
                    directive,
                    "ENDPOINT_UNREACHABLE",
                    "REGZA control failed"
                )

            print(f"REGZA command accepted: {action}")

            response_header = make_header(
                "Alexa", "Response"
            )
            response_header["correlationToken"] = (
                header["correlationToken"]
            )

            return {
                "context": {
                    "properties": [
                        {
                            "namespace": "Alexa.PowerController",
                            "name": "powerState",
                            "value": state,
                            "timeOfSample": datetime.now(
                                timezone.utc
                            ).isoformat().replace("+00:00", "Z"),
                            "uncertaintyInMilliseconds": 0
                        }
                    ]
                },
                "event": {
                    "header": response_header,
                    "endpoint": {
                        "endpointId": directive["endpoint"]["endpointId"]
                    },
                    "payload": {}
                }
            }

    # Unsupported directive
    error_header = make_header("Alexa", "ErrorResponse")

    if "correlationToken" in header:
        error_header["correlationToken"] = header["correlationToken"]

    error = {
        "header": error_header,
        "payload": {
            "type": "INVALID_DIRECTIVE",
            "message": "Unsupported directive"
        }
    }

    if "endpoint" in directive:
        error["endpoint"] = {
            "endpointId": directive["endpoint"]["endpointId"]
        }

    return {"event": error}
