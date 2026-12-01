
import hmac

from flask import Blueprint, request, jsonify
import requests

from regza_control import RegzaController


def create_regza_gateway(config, token):

    if not isinstance(token, str) or not token:
        raise ValueError("Gateway token is required")

    bp = Blueprint("regza_gateway", __name__)

    @bp.post("/regza/control")
    def control():

        # Gateway authentication
        authorization = request.headers.get(
            "Authorization", ""
        )

        if not hmac.compare_digest(
            authorization.encode("utf-8"),
            f"Bearer {token}".encode("utf-8"),
        ):
            return jsonify(status="unauthorized"), 401

        # Request validation
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(status="invalid_request"), 400

        action = data.get("action")

        if action not in ("power_on", "power_off"):
            return jsonify(
                status="unsupported_action"
            ), 400

        # REGZA control
        controller = RegzaController(
            regza_ip=config["ip"],
            user_id=config["user_id"],
            user_pw=config["user_pw"],
        )

        try:
            result = controller.send_key(action)

        except requests.exceptions.Timeout:
            return jsonify(status="timeout"), 504

        except requests.exceptions.RequestException:
            return jsonify(status="connection_error"), 502

        if not result:
            return jsonify(status="regza_error"), 502

        return jsonify(
            status="ok",
            action=action,
        ), 200

    return bp
