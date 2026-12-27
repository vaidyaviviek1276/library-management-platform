from dataclasses import dataclass, field, asdict


@dataclass
class Book:
    book_id: str
    title: str
    author: str
    isbn: str
    total_copies: int = 1
    available_copies: int = field(init=False)

    def __post_init__(self):
        for name in ("book_id", "title", "author", "isbn"):
            value = getattr(self, name)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is mandatory.")

            setattr(self, name, value.strip())

        if type(self.total_copies) is not int or self.total_copies < 1:
            raise ValueError("Total copies must be a positive integer.")

        self.available_copies = self.total_copies

    def to_dict(self):
        return asdict(self)
