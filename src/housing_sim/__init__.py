"""State housing reform simulator (team CAPPies Girls).

Estimates how three state-level reforms change new housing production over
five years relative to a no-change baseline:

* ADU legalization (one detached/semi-detached ADU per single-family lot)
* Elimination of minimum parking requirements
* A 50% cut in development fees ($50,000/unit assumed)

Modules
-------
config       Load assumptions (config/assumptions.yaml) into typed objects.
acquire      Download and clean public Census data (Building Permits Survey, ACS).
data         Load the cleaned state inputs the model needs.
model        The model itself: baseline and scenario equations (pure functions).
uncertainty  Monte Carlo ranges and one-at-a-time sensitivity (tornado).
"""

__version__ = "1.0.0"
