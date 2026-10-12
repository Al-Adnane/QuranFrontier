"""Qibla — great-circle bearing and distance to the Kaaba.

PRACTICE. Every Muslim faces the Kaaba for prayer (Quran 2:144). The
correct direction from any point on Earth is the initial great-circle
bearing — standard geodesy, and the reason this computation exists in
every prayer app.
"""
import math
from typing import Dict

KAABA_LAT = 21.4225
KAABA_LON = 39.8262
EARTH_RADIUS_KM = 6371.0


class Qibla:
    kind = "PRACTICE"
    source = "Quran 2:144 (turn your face toward al-Masjid al-Haram)"

    def compute(self, lat: float, lon: float) -> Dict:
        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise ValueError("latitude must be in [-90,90], longitude in [-180,180]")

        p1, l1 = math.radians(lat), math.radians(lon)
        p2, l2 = math.radians(KAABA_LAT), math.radians(KAABA_LON)
        dl = l2 - l1

        # Initial great-circle bearing
        y = math.sin(dl) * math.cos(p2)
        x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
        bearing = (math.degrees(math.atan2(y, x)) + 360) % 360

        # Haversine distance
        dp = p2 - p1
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        distance = 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))

        return {
            "qibla_bearing_deg": round(bearing, 2),
            "distance_km": round(distance, 1),
            "source": self.source,
        }

    def verify(self) -> bool:
        # From the Kaaba itself distance is ~0
        r = self.compute(KAABA_LAT, KAABA_LON)
        assert r["distance_km"] < 1
        # Casablanca faces roughly east (qibla ~91-95 deg)
        r = self.compute(33.5731, -7.5898)
        assert 85 <= r["qibla_bearing_deg"] <= 100
        # Jakarta faces roughly west-northwest (~295 deg)
        r = self.compute(-6.2088, 106.8456)
        assert 285 <= r["qibla_bearing_deg"] <= 300
        return True
