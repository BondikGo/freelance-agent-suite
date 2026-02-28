"""Simple CSV importer to mimic Google Sheets data."""

import csv
import logging


class SheetsImporter:
    def __init__(self, config: dict):
        self.csv_path = config.get("csv_path")
        logging.debug(f"SheetsImporter will read {self.csv_path}")

    def import_csv(self):
        leads = []
        try:
            with open(self.csv_path, newline="") as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    leads.append(row)
        except FileNotFoundError:
            logging.warning(f"CSV file not found: {self.csv_path}")
        return leads
