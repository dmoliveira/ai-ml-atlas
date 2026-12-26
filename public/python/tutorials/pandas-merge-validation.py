"""Audit a many-to-one join with duplicate keys and a missing station."""

# %% Preserve the unit of observation
import pandas as pd

rides = pd.DataFrame({
    "ride": [1, 2, 3, 4],
    "station": ["A", "B", "A", "C"],
    "minutes": [10, 5, 20, 7],
})
lookup = pd.DataFrame({
    "station": ["A", "A", "B"],
    "zone": ["west", "east", "north"],
})
print(len(rides), "rides,", rides.minutes.sum(), "minutes")

# %% Catch a lookup that changes a total
bad = rides.merge(lookup, how="left", on="station")
print(len(bad), "rows,", bad.minutes.sum(), "minutes")
try:
    rides.merge(lookup, on="station", validate="many_to_one")
except pd.errors.MergeError:
    duplicates = lookup.station.duplicated(keep=False)
    print("Review", lookup.loc[duplicates, "station"].unique().tolist())

# %% Check uniqueness and coverage separately
# The operator confirms that A was in the west zone on these dates.
zones = pd.DataFrame({"station": ["A", "B"], "zone": ["west", "north"]})
clean = rides.merge(zones, on="station", how="left",
                    validate="many_to_one", indicator=True)
missing = clean.loc[clean["_merge"] == "left_only", "station"]
print("No zone", missing.tolist())
print(len(clean), "rows,", clean.minutes.sum(), "minutes")
assert clean.ride.is_unique and set(clean.ride) == set(rides.ride)
assert clean.minutes.sum() == rides.minutes.sum()
