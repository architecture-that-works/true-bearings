"""Makes the ids of blocks safe for a format, without two blocks sharing one."""

import re
from collections.abc import Sequence


def safe_ids(
    ids: Sequence[str], reserved: re.Pattern[str], refused: re.Pattern[str]
) -> dict[str, str]:
    """Each id with the id to write. Only one that the format does not allow changes.

    ``reserved`` matches a whole word that is no id, ``refused`` a character that no id has.
    """

    def allowed(id: str) -> bool:
        starts_well = re.match("[A-Za-z]", id)
        return bool(starts_well) and not (reserved.fullmatch(id) or refused.search(id))

    # An allowed id is claimed first, so that a changed one never takes it.
    safe = {id: id for id in ids if allowed(id)}
    for id in ids:
        if id in safe:
            continue
        new = refused.sub("_", id)
        if not re.match("[A-Za-z]", new):
            new = f"b{new}"
        while not allowed(new) or new in safe.values():
            new += "_"
        safe[id] = new
    return safe
