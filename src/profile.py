"""User profile and matching logic."""

from typing import Dict


class Profile:
    def __init__(self, data: Dict):
        self.skills = data.get("skills", [])
        self.hourly_rate = data.get("hourly_rate")
        self.preferred_tags = data.get("preferred_tags", [])


def match(job: Dict, profile: Profile) -> bool:
    # simplistic matcher: check if any preferred tag in job tags
    tags = job.get("tags", [])
    if profile.preferred_tags:
        return any(t in tags for t in profile.preferred_tags)
    return True
