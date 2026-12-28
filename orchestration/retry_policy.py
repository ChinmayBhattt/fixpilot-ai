"""Bounded retry policy with exponential backoff."""
from dataclasses import dataclass


@dataclass
class RetryPolicy:
    max_retries: int = 3
    base_delay_seconds: float = 2.0
    max_delay_seconds: float = 60.0

    def can_retry(self, attempt_number: int) -> bool:
        """Return True if another attempt is permitted under the configured bound."""
        return attempt_number < self.max_retries

    def next_delay_seconds(self, attempt_number: int) -> float:
        """Calculate capped exponential backoff delay."""
        delay = self.base_delay_seconds * (2 ** max(0, attempt_number - 1))
        return min(self.max_delay_seconds, delay)
