# tools/delivery_zone_tool.py — Check if postcode is within 10km delivery zone

import asyncio
import json
import math

TOOL_DEF = {
    "name": "delivery_zone",
    "description": (
        "Check whether a customer's postcode or suburb is within Tres Bakery's "
        "10km delivery zone. Use this when the customer asks if we deliver to their area."
    ),
    "schema": {
        "postcode": "string — the customer's postcode or suburb name"
    }
}

# Bakery location (centre point)
BAKERY_LAT = -33.8688
BAKERY_LNG = 151.2093

# Local postcode → coordinates map (extend as needed)
POSTCODE_COORDS = {
    "2000": (-33.8688, 151.2093), "2010": (-33.8796, 151.2155),
    "2011": (-33.8731, 151.2237), "2015": (-33.8961, 151.1954),
    "2016": (-33.9167, 151.1500), "2017": (-33.9050, 151.1900),
    "2018": (-33.9167, 151.2167), "2020": (-33.9369, 151.1644),
    "2021": (-33.8939, 151.2294), "2022": (-33.8939, 151.2500),
    "2023": (-33.8667, 151.2667), "2024": (-33.8667, 151.2833),
    "2025": (-33.8833, 151.2667), "2026": (-33.8667, 151.3000),
    "2027": (-33.8500, 151.2667), "2028": (-33.8333, 151.2667),
    "2029": (-33.9000, 151.2500), "2030": (-33.8667, 151.3167),
    "2031": (-33.9167, 151.2500), "2032": (-33.9167, 151.1833),
    "2033": (-33.9333, 151.2500), "2034": (-33.9500, 151.2500),
    "2035": (-33.9500, 151.2167), "2036": (-33.9667, 151.2333),
    "2037": (-33.8833, 151.1833), "2038": (-33.9000, 151.1833),
    "2039": (-33.8667, 151.1833), "2040": (-33.8833, 151.1500),
    "2041": (-33.8667, 151.1667), "2042": (-33.9000, 151.1667),
    "2043": (-33.9167, 151.1667), "2044": (-33.9333, 151.1667),
    "2045": (-33.8667, 151.1333), "2046": (-33.8500, 151.1333),
    "2047": (-33.8333, 151.1667), "2048": (-33.9000, 151.1333),
    "2049": (-33.8167, 151.1833), "2050": (-33.9000, 151.2333),
}

# Cache results
_zone_cache = {}

def _haversine(lat1, lng1, lat2, lng2) -> float:
    """Return distance in km between two coordinates."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2)
    return R * 2 * math.asin(math.sqrt(a))

def check_zone(postcode: str) -> dict:
    postcode = postcode.strip().replace(" ", "")

    if postcode in _zone_cache:
        return _zone_cache[postcode]

    coords = POSTCODE_COORDS.get(postcode)
    if not coords:
        result = {
            "within_range": None,
            "postcode":     postcode,
            "message":      (
                f"Sorry, I don't have location data for postcode {postcode}. "
                "Please call us at (555) 214-8830 to confirm delivery availability."
            )
        }
    else:
        dist = round(_haversine(BAKERY_LAT, BAKERY_LNG, coords[0], coords[1]), 2)
        within = dist <= 10.0
        result = {
            "within_range": within,
            "postcode":     postcode,
            "distance_km":  dist,
            "message": (
                f"Great news! Postcode {postcode} is {dist}km away — within our delivery zone. Delivery fee is $5."
                if within else
                f"Sorry, postcode {postcode} is {dist}km away, which is outside our 10km delivery zone. "
                "You're welcome to collect in store Tuesday–Sunday, 7:30AM–6PM."
            )
        }

    _zone_cache[postcode] = result
    return result

async def run(args: dict) -> str:
    try:
        postcode = args.get("postcode", "").strip()
        if not postcode:
            return "Please provide a postcode to check delivery availability."

        result = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(None, check_zone, postcode),
            timeout=5
        )
        return json.dumps(result)

    except asyncio.TimeoutError:
        return "Delivery zone check timed out."
    except Exception as e:
        return f"Delivery zone error: {str(e)}"