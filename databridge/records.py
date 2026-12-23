from dataclasses import dataclass

@dataclass(frozen=True)
class Reading:
    source: str
    external_id: str
    value: int

class ReadingStore:
    def __init__(self):
        self._rows = {}

    def save(self, reading):
        key = (reading.source, reading.external_id)
        existing = self._rows.get(key)
        if existing is None:
            self._rows[key] = reading
            return "inserted"
        if existing.value == reading.value:
            return "duplicate"
        return "conflict"

    def all(self):
        return list(self._rows.values())
