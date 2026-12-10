#!/usr/bin/env python3
"""Download Project Lucretius's first raw NASA snapshot (standard library only)."""
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ENDPOINT = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "raw"
# Identifiers, discovery context, and flags: keep controversial records flagged.
CONTEXT = """pl_name hostname sy_snum sy_pnum discoverymethod disc_year
 disc_facility disc_refname pl_controv_flag pl_bmassprov
 st_spectype st_spectype_reflink st_metratio""".split()
# Earth units for mass/radius; days, au, degrees for orbital quantities.
# Temperature is equilibrium temperature, NOT a measured surface temperature.
# Stellar luminosity is log10(Solar); age is Gyr; distance is parsecs.
MEASUREMENTS = """pl_bmasse pl_rade pl_dens pl_eqt pl_insol
 pl_orbper pl_orbsmax pl_orbeccen pl_orbincl
 st_teff st_mass st_rad st_lum st_age st_met st_logg""".split()
COLUMNS = CONTEXT + [name + suffix for name in MEASUREMENTS
                     for suffix in ("", "err1", "err2", "lim", "_reflink")]
COLUMNS += ["sy_dist", "sy_disterr1", "sy_disterr2", "sy_dist_reflink"]


def fetch(query, format="csv"):
    """Use the public TAP endpoint; no API key or third-party packages needed."""
    url = ENDPOINT + "?" + urlencode({"query": query, "format": format})
    with urlopen(url, timeout=120) as response:
        return response.read()


def main():
    # Verify every selected field against the live schema before downloading.
    schema_query = ("select column_name,datatype,description,unit "
                    "from TAP_SCHEMA.columns where table_name = 'pscomppars'")
    schema = json.loads(fetch(schema_query, "json"))
    available = {column["column_name"] for column in schema}
    missing = set(COLUMNS) - available
    if missing:
        raise RuntimeError(f"NASA schema changed; missing columns: {sorted(missing)}")

    # No TOP, quality filter, or 2,500-record selection: acquire the whole table.
    query = "select " + ",".join(COLUMNS) + " from pscomppars order by pl_name"
    raw = fetch(query)
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != COLUMNS:
        raise RuntimeError("Unexpected CSV header; refusing to save the response")
    rows = list(reader)
    if not rows or any(None in row or None in row.values() for row in rows):
        raise RuntimeError("Empty or malformed CSV response")
    names = [row["pl_name"] for row in rows]
    if not all(names) or len(names) != len(set(names)):
        raise RuntimeError("Expected one named record per planet")
    expected = json.loads(fetch("select count(*) as n from pscomppars", "json"))[0]["n"]
    if len(rows) != int(expected):
        raise RuntimeError("Row count differs from NASA; retry (table may have changed)")

    # Preserve the original CSV bytes: blanks stay missing; no imputation,
    # rounding, derived quantities, synthetic examples, or training labels.
    # err1/err2 retain NASA's signed upper/lower errors; lim retains limits.
    # References and pl_bmassprov preserve NASA-calculated value provenance.
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / "nasa_pscomppars.csv"
    temporary = target.with_suffix(".csv.tmp")
    temporary.write_bytes(raw)
    temporary.replace(target)
    metadata = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": ENDPOINT, "table": "pscomppars", "query": query,
        "row_count": len(rows), "column_count": len(COLUMNS),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "missing_counts": {c: sum(r[c] == "" for r in rows) for c in COLUMNS},
        "columns": [next(s for s in schema if s["column_name"] == c) for c in COLUMNS],
        "notes": "Unmodified NASA CSV. Composite rows can mix references and contain "
                 "NASA-calculated values; blanks remain unknown. No habitability/life labels.",
        "documentation": [
            "https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html",
            "https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html",
            "https://exoplanetarchive.ipac.caltech.edu/docs/pscp_about.html"],
    }
    target.with_suffix(".metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Saved {len(rows):,} planets, {len(COLUMNS)} columns to {target}")
    for column in ("pl_bmasse", "pl_rade", "pl_eqt", "st_age"):
        print(f"  {column}: {metadata['missing_counts'][column]:,} missing")


if __name__ == "__main__":
    main()
