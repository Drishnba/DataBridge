from dataclasses import dataclass

@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int
    errors: tuple = ()

class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        count = 0
        errors = []
        for line_number, line in enumerate(lines, start=1):
            try:
                reading = self.decoder.decode(source, line)
                outcome = self.store.save(reading)
                if outcome == "inserted":
                    count += 1
                elif outcome == "conflict":
                    errors.append({"line": line_number, "reason": "conflict: existing value differs"})
            except ValueError as exc:
                errors.append({"line": line_number, "reason": str(exc)})
        status = "SUCCESS" if not errors else ("PARTIAL" if count or any(e["reason"].startswith("conflict") for e in errors) else "FAILED")
        return ImportResult(status, count, tuple(errors))
