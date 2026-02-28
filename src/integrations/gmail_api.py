"""Minimal Gmail integration using OAuth2 credentials.

In a real application you'd use `google-api-python-client` and handle token storage.
"""

import logging


class GmailClient:
    def __init__(self, config: dict):
        self.credentials_path = config.get("credentials_path")
        self.from_address = config.get("from_address")
        # TODO: load OAuth2 credentials and create service
        logging.debug(f"Initialized GmailClient with {self.credentials_path}")

    def send(self, message: str):
        # placeholder for sending an email
        logging.info(f"Sending email from {self.from_address}:\n{message}")
        # in production, call Gmail API's `users.messages.send`
