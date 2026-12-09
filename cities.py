"""The 20 tracked cities, shared by the hourly logger and the daily history script.

Picked for seasonality contrast: Germany + Vattenfall's core markets (Nordics, Netherlands, UK),
the main EU capitals from maritime to continental to Mediterranean climate, and four
non-European cities, two of them in the southern hemisphere (seasons reversed).
Coordinates = city centre, so the live API and the archive grid cell point at the same place.
"""

CITIES = [
    # name, country, lat, lon
    ("Hamburg", "DE", 53.55, 9.99),
    ("Berlin", "DE", 52.52, 13.40),
    ("Munich", "DE", 48.14, 11.58),
    ("London", "GB", 51.51, -0.13),
    ("Amsterdam", "NL", 52.37, 4.90),
    ("Brussels", "BE", 50.85, 4.35),
    ("Paris", "FR", 48.86, 2.35),
    ("Copenhagen", "DK", 55.68, 12.57),
    ("Stockholm", "SE", 59.33, 18.07),
    ("Oslo", "NO", 59.91, 10.75),
    ("Helsinki", "FI", 60.17, 24.94),
    ("Warsaw", "PL", 52.23, 21.01),
    ("Vienna", "AT", 48.21, 16.37),
    ("Madrid", "ES", 40.42, -3.70),
    ("Rome", "IT", 41.90, 12.50),
    ("Istanbul", "TR", 41.01, 28.98),
    ("New York", "US", 40.71, -74.01),
    ("Tokyo", "JP", 35.68, 139.69),
    ("Sydney", "AU", -33.87, 151.21),
    ("Cape Town", "ZA", -33.92, 18.42),
]
