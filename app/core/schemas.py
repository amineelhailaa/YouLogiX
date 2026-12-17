"""Field types and base classes shared by the modules' schemas."""

from typing import Annotated, ClassVar, Self

from pydantic import AfterValidator, BaseModel, EmailStr, StringConstraints, model_validator

# Surrounding spaces are removed before the length is checked.
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
# Single spaces are accepted but not saved: "06 12 34 56 78" becomes "0612345678".
Phone = Annotated[
    str,
    StringConstraints(strip_whitespace=True, pattern=r"^\+?( ?[0-9]){8,19}$"),
    AfterValidator(lambda phone: phone.replace(" ", "")),
]
PostalCode = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[0-9]{5}$")]
Email = Annotated[EmailStr, AfterValidator(str.lower)]


class PartialUpdate(BaseModel):
    """Base of the PATCH schemas: fields that are not sent stay unchanged.

    Sending null is refused, because most columns cannot be empty. List the
    exceptions in nullable_fields. Services read the changes with
    model_dump(exclude_unset=True).
    """

    nullable_fields: ClassVar[frozenset[str]] = frozenset()

    @model_validator(mode="after")
    def refuse_null(self) -> Self:
        """Refuse fields explicitly set to null."""
        for field in self.model_fields_set - self.nullable_fields:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self
