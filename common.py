from dataclasses import dataclass
from decimal import Decimal

class LibraryError(Exception):
    """Base exception for all library domain errors."""
    pass


class InvalidInputError(LibraryError):
    """Raised when invalid, negative, null, or out-of-range inputs are provided."""
    pass


class BookNotAvailableError(LibraryError):
    """Raised when attempting to borrow a book that is already loaned out."""
    pass


class BorrowLimitExceededError(LibraryError):
    """Raised when a member reaches their maximum allowed active loans."""
    pass

@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "TRY"

    def __post_init__(self):
        if not isinstance(self.amount, Decimal):
            try:
                object.__setattr__(self, "amount", Decimal(str(self.amount)))
            except Exception as exc:
                raise InvalidInputError("Invalid monetary amount.") from exc
        if self.amount < Decimal("0"):
            raise InvalidInputError("Money amount cannot be negative.")
        if not self.currency or not isinstance(self.currency, str):
            raise InvalidInputError("Currency must be a valid non-empty string.")
    def _validate_same_currency(self, other):
        if not isinstance(other, Money):
            raise TypeError("Arithmetic operations require another Money instance.")
        if self.currency != other.currency:
            raise ValueError(f"Currency mismatch: cannot combine {self.currency} and {other.currency}.")
    def __add__(self, other):
        self._validate_same_currency(other)
        return Money(self.amount + other.amount, self.currency)
    def __sub__(self, other):
        self._validate_same_currency(other)
        if self.amount < other.amount:
            raise InvalidInputError("Subtraction cannot result in negative Money.")
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, factor):
        if not isinstance(factor, (int, float, Decimal)) or factor < 0:
            raise InvalidInputError("Multiplier must be a non-negative number.")
        result = (self.amount * Decimal(str(factor))).quantize(Decimal("0.01"))
        return Money(result, self.currency)

    def __str__(self):
        return f"{self.amount:.2f} {self.currency}"


@dataclass(frozen=True)
class OperationLog:
    timestamp: str
    operation_type: str  
    entity_id: int
    value: Money
    resulting_state: str

    def to_dict(self):
        return {
            "timestamp": self.timestamp,
            "operation_type": self.operation_type,
            "entity_id": self.entity_id,
            "value": str(self.value.amount),
            "currency": self.value.currency,
            "resulting_state": self.resulting_state,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            timestamp=data["timestamp"],
            operation_type=data["operation_type"],
            entity_id=data["entity_id"],
            value=Money(Decimal(data["value"]), data.get("currency", "TRY")),
            resulting_state=data["resulting_state"],
        )

    