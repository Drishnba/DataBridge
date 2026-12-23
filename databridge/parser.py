from .records import Reading

class CsvDecoder:
    def decode(self, source, line):
        parts = line.split(",")
        if len(parts) != 2:
            raise ValueError("expected exactly two comma-separated fields")
        external_id, raw_value = (part.strip() for part in parts)
        if not external_id:
            raise ValueError("external_id must not be empty")
        try:
            value = int(raw_value)
        except ValueError as exc:
            raise ValueError("value must be an integer") from exc
        if value < 0:
            raise ValueError("value must be non-negative")
        return Reading(source, external_id, value)
