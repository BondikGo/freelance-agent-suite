"""Stub for Upwork scraping or API calls."""

import logging


class UpworkScraper:
    def __init__(self, config: dict):
        self.api_key = config.get("api_key")
        logging.debug("UpworkScraper initialized (stub)")

    def fetch_listings(self):
        # NOTE: scraping Upwork without permission is against terms of service.
        # This method returns static dummy data for demonstration.
        logging.info("Fetching Upwork listings (stub)")
        return [
            {"name": "Sample Project", "budget": 1000, "details": "..."},
        ]
