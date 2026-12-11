"""Logging demo: the same logical defect located with logs instead of print()."""

import logging
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "buggy"))
import e3_logical_error as buggy  # noqa: E402

LOG = Path(__file__).resolve().parents[1] / "reports" / "debugging" / "logging_demo.log"
LOG.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(levelname)-7s %(name)s:%(lineno)d %(message)s",
                    handlers=[logging.FileHandler(LOG, mode="w"), logging.StreamHandler()])
log = logging.getLogger("qonaqhub.pricing")

ci, co = date(2027, 3, 10), date(2027, 3, 12)
log.info("Booking request check_in=%s check_out=%s price=25000", ci, co)
nights = buggy.calculate_nights(ci, co)
log.debug("calculate_nights returned %s (expected %s)", nights, (co - ci).days)
if nights != (co - ci).days:
    log.warning("Nights mismatch: business rule says check-out day is not a night")
total = buggy.total_price("25000", ci, co)
log.error("Total %s differs from expected 50000 -> logical defect in calculate_nights()", total)
