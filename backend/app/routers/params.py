"""Shared path-parameter types.

BUG-006 (found by OWASP ZAP API scan): /api/hotels/8344676290098970843 returned 500 because the id
does not fit PostgreSQL INTEGER (NumericValueOutOfRange). Every id path parameter is now validated
against the INTEGER range, so such requests get 422 instead of reaching the database.
"""

from typing import Annotated

from fastapi import Path

PG_INT_MAX = 2_147_483_647

DbId = Annotated[int, Path(ge=1, le=PG_INT_MAX, description="Database id (PostgreSQL INTEGER)")]
