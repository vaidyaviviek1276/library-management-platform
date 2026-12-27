from dataclasses import dataclass, field, asdict


@dataclass
class User:
    user_id: str
    name: str
    email: str
    role: str = "Student"
    active_loans: int = field(init=False, default=0)

    def __post_init__(self):
        for name in ("user_id", "name", "email"):
            value = getattr(self, name)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is mandatory.")

            setattr(self, name, value.strip())

        if self.role not in ("Student", "Faculty"):
            raise ValueError("Role must be Student or Faculty.")

    def to_dict(self):
        return asdict(self)
