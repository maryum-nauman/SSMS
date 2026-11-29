"""Foreign methods for storing datetimes in MongoDB as ISO strings."""
from datetime import datetime

from pydantic import BaseModel


# foreign method, should be in server (pydantic.BaseModel)
def to_document(model: BaseModel, *date_fields: str) -> dict:
    """Dump a model for MongoDB, storing the given datetime fields as ISO strings."""
    doc = model.model_dump()
    for field in date_fields:
        doc[field] = doc[field].isoformat()
    return doc

# foreign method, should be in server (the dict returned by Motor)
def parse_dates(doc: dict, *date_fields: str) -> dict:
    """Turn ISO-string datetime fields of a stored document back into datetimes."""
    for field in date_fields:
        if isinstance(doc.get(field), str):
            doc[field] = datetime.fromisoformat(doc[field])
    return doc
