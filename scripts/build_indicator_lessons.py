"""Build the five indicator lessons from the locked profiles and authored study notes."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRAINING = ROOT / "data/training"
PILOT = TRAINING / "pilot/indicator_lessons"
FIELDS = ("planet_mass", "planet_radius", "incoming_starlight", "host_star_temperature",
          "equilibrium_temperature")


def encode(row):
    return json.dumps(row, ensure_ascii=False, allow_nan=False)


def collect(profile, note, rubric):
    measurements = {key: profile["measurements"][key] for key in FIELDS}
    unknown = rubric["missing_evidence"]
    evidence = {key: {"status": "unknown", "interpretation": unknown, "sources": []}
                for key in rubric["indicators"]}
    # These fields constrain physical conditions; catalogs do not measure surface
    # pressure or identify an atmosphere's molecules simply by listing a spectrum.
    flux = measurements["incoming_starlight"]
    if flux["value"] is not None:
        evidence["starlight"] = {
            "status": "catalog constraint",
            "interpretation": "Use the reported incident flux, uncertainty and limit flag.",
            "sources": ["incoming_starlight", "host_star_temperature"]}
    evidence["surface_conditions"]["interpretation"] = (
        "Surface temperature and pressure are unknown in this packet. "
        "The equilibrium temperature is a model estimate.")
    if measurements["equilibrium_temperature"]["value"] is not None:
        evidence["surface_conditions"]["sources"] = ["equilibrium_temperature"]
    if all(measurements[key]["value"] is not None for key in ("planet_mass", "planet_radius")):
        evidence["rocky_surface"] = {
            "status": "indirect constraint",
            "interpretation": "Mass and radius constrain bulk composition. Surface exposure is unknown.",
            "sources": ["planet_mass", "planet_radius"]}
    # Only an explicit, sourced study annotation changes a gas or water assessment.
    for indicator, annotation in note["annotations"].items():
        if indicator not in evidence or not annotation["sources"]:
            raise ValueError(f"Invalid annotation for {indicator}")
        for source in annotation["sources"]:
            if source not in measurements and source not in note["studies"]:
                raise ValueError(f"Missing source: {source}")
        evidence[indicator] = annotation
    archive = profile["atmospheric_spectroscopy"]
    return {"planet": profile["planet_name"], "split": profile["split"], "baseline": rubric["baseline"],
            "measurements": measurements, "archive_entry_count": archive["spectrum_entry_count"],
            "archive_status": archive["status"], "study_findings": note["studies"], "indicators": evidence}


def prompt(packet, question):
    lines = [question, "", "Supplied evidence for " + packet["planet"]]
    for key, m in packet["measurements"].items():
        ref = m["reference"]
        citation = f"{ref['citation']} ({ref['url']})" if ref else "reference unavailable"
        lines.append(f"- {key}: {m['value']} {m['unit']} | upper/lower uncertainties: "
                     f"{m['upper_uncertainty']}, {m['lower_uncertainty']} | limit flag: "
                     f"{m.get('limit_flag')} | {citation}")
    lines.append(f"- Spectrum entries in this NASA snapshot: {packet['archive_entry_count']}.")
    for paper in packet["study_findings"].values():
        lines.append(f"- {paper['finding']} {paper['url']}")
    return "\n".join(lines)


def main():
    rubric = json.loads((ROOT / "docs/indicators.json").read_text())
    notes = json.loads((PILOT / "pilot_lesson_notes.json").read_text())
    with (TRAINING / "planet_profiles.jsonl").open() as f:
        profiles = {p["planet_name"]: p for p in map(json.loads, f) if p["planet_name"] in notes}
    instruction = ("Assess the supplied evidence using Project Lucretius's indicators: "
                   + ", ".join(item["name"] for item in rubric["indicators"].values())
                   + ". Distinguish observations, model inferences and unknowns. "
                     "Assess habitability and evidence of existing life separately when relevant.")
    cards, lessons = [], []
    review = ["# Five questions about interpreting exoplanet evidence",
              "Draft training answers for the eight-indicator baseline. Each answer uses only "
              "the accompanying NASA profile measurements and cited findings."]
    for name, note in notes.items():
        packet = collect(profiles[name], note, rubric)
        if packet["split"] != "training":
            raise ValueError(f"Expected a training profile: {name}")
        cards.append(packet)
        user_text = prompt(packet, note["question"])
        lessons.append({"messages": [{"role": "system", "content": instruction},
                                     {"role": "user", "content": user_text},
                                     {"role": "assistant", "content": note["answer"]}]})
        sources = [m["reference"] for m in packet["measurements"].values() if m["reference"]]
        links = {s["url"]: s["citation"] for s in sources}
        links.update({v["url"]: k for k, v in packet["study_findings"].items()})
        review.extend(["## " + name, note["question"], note["answer"],
                       "Sources: " + " · ".join(f"[{label}]({url})" for url, label in links.items())])
    for filename, records in (("planet_evidence.jsonl", cards), ("training_examples.jsonl", lessons)):
        (PILOT / filename).write_text("".join(encode(r) + "\n" for r in records), encoding="utf-8")
    (PILOT / "review.md").write_text("\n\n".join(review) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
