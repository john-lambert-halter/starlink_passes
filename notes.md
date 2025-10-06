# Starlink Passes
Calculate satellite passes over a given point on earth.

## Setup
- Create virtual environment
`python3 -m venv .venv`
- Activate venv
`source .venv/bin/activate`
- Install dependencies
`python3 -m pip install -r requirements.txt`

## Data
- Get starlink tle data from celestrak
`https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=tle`
- Optionally filter for DTC satellites?
`python3 filter_starlink_dtc.py`

---

The starlink_passes.py script can calculate upcoming passes for a given position on earth, denoted by latitude and longitude and altitude.

It can then use that information to compute how many satellites are overhead at a certain time. This information could theoretically be used to ensure high availablilty for certain periods of data transmission.

The current data indicates that for at least positions in New Zealand, we can expect to have near 100% coverage.

This pass data could also be used as events for simulating the direct to cell solution that Halter will implement.