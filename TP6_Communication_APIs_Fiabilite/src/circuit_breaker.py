"""Circuit breaker minimal pour illustrer la resilience cote client."""

import time
from enum import Enum
from typing import Callable, TypeVar

T = TypeVar("T")


class State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, reset_timeout: float = 5.0):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failures = 0
        self.state = State.CLOSED
        self.opened_at = 0.0

    def call(self, func: Callable[[], T]) -> T:
        if self.state == State.OPEN:
            if time.time() - self.opened_at >= self.reset_timeout:
                self.state = State.HALF_OPEN
            else:
                raise RuntimeError("Circuit ouvert: appel bloque pour proteger le service")

        try:
            result = func()
        except Exception:
            self._record_failure()
            raise

        self._record_success()
        return result

    def _record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.state = State.OPEN
            self.opened_at = time.time()

    def _record_success(self) -> None:
        self.failures = 0
        self.state = State.CLOSED


if __name__ == "__main__":
    cb = CircuitBreaker(failure_threshold=2, reset_timeout=3)

    def service_en_panne():
        raise TimeoutError("Service trop lent")

    for i in range(4):
        try:
            cb.call(service_en_panne)
        except Exception as exc:
            print(f"Tentative {i+1}: {exc} | Etat={cb.state.value}")
