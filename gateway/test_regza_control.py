
import argparse
import tomllib
from pathlib import Path

from regza_control import RegzaController


parser = argparse.ArgumentParser()
parser.add_argument("action", choices=["on", "off"])
args = parser.parse_args()

secret_file = (
    Path.home() / ".config" / "pinoko" / "secrets.toml"
)

with secret_file.open("rb") as file:
    config = tomllib.load(file)["regza"]

controller = RegzaController(
    regza_ip=config["ip"],
    user_id=config["user_id"],
    user_pw=config["user_pw"],
)

if args.action == "on":
    result = controller.power_on()
else:
    result = controller.power_off()

print(f"Power {args.action.upper()}: {result}")
