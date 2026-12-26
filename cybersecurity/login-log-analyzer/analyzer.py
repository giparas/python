import csv
from pathlib import Path

log_file = Path(__file__).with_name("logins.csv")

with log_file.open(encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        username = row["username"]
        result = row["result"]
        print(username, result)
