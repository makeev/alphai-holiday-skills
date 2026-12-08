"""Group confirmed issuer hits around independent Form 4 purchases. Read JSON on stdin."""

import json
import sys
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

MARKET = ZoneInfo("America/New_York")


def timestamp(value):
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        raise ValueError("archive_floor and time_published require a UTC offset")
    return moment


def timeline(cluster, items, archive_floor, search_complete):
    buyers = [buyer for buyer in cluster["buyers_detail"] if buyer["role"] == "independent"]
    if not buyers:
        raise ValueError("the cluster has no independent buyers")
    if not isinstance(search_complete, bool):
        raise ValueError("search_complete must be a boolean")

    first = min(date.fromisoformat(buyer["first_date"]) for buyer in buyers)
    last = max(date.fromisoformat(buyer["last_date"]) for buyer in buyers)
    start = first - timedelta(days=14)
    floor = timestamp(archive_floor)
    coverage = "complete"
    if floor >= datetime.combine(first, time.min, MARKET):
        coverage = "outside_archive"
    elif not search_complete or floor > datetime.combine(start, time.min, MARKET):
        coverage = "partial"

    periods = {"before": [], "during": [], "after": []}
    for item in items:
        moment = timestamp(item["time_published"])
        day = moment.astimezone(MARKET).date()
        if moment < floor or day < start:
            continue
        if day < first:
            period = "before"
        elif day <= last:
            period = "during"
        else:
            period = "after"
        periods[period].append(item["uid"])

    return {"first_trade": first.isoformat(), "last_trade": last.isoformat(),
            "before_coverage": coverage, **periods}


if __name__ == "__main__":
    try:
        print(json.dumps(timeline(**json.load(sys.stdin)), indent=2))
    except (KeyError, TypeError, ValueError) as error:
        sys.exit(f"Invalid timeline input: {error}")
