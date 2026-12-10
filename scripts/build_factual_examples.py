"""Build one evidence-reading Q&A for each planet in the locked training cohort."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

TRAINING = Path(__file__).resolve().parents[1] / "data" / "training"
EXPECTED_PLANETS = 1451

# Each question comes with three catalog entries. The model must read the relevant one.
FIELD_GROUPS = (
    ("planet_radius", "planet_mass", "incoming_starlight"),
    ("orbital_period", "orbital_eccentricity", "orbital_inclination"),
    ("equilibrium_temperature", "host_star_temperature", "stellar_age"),
)
QUESTIONS = {
    "planet_radius": "What radius does the catalog report for {name}?",
    "planet_mass": "What mass does the catalog report for {name}?",
    "incoming_starlight": "How much starlight does {name} receive relative to Earth?",
    "orbital_period": "How long does {name} take to complete one orbit?",
    "orbital_eccentricity": "What does the catalog report about the eccentricity of the orbit of {name}?",
    "orbital_inclination": "What orbital inclination does the catalog give for {name}?",
    "equilibrium_temperature": "What equilibrium temperature is estimated for {name}?",
    "host_star_temperature": "What effective temperature is reported for the star that {name} orbits?",
    "stellar_age": "What age is reported for the host star of {name}?",
}
UNITS = {
    "Earth Radius": "Earth radii", "Earth Mass": "Earth masses",
    "Earth Flux": "times Earth's incoming starlight", "deg": "degrees",
    "dimensionless": "(dimensionless)", "days": "days", "K": "K", "Gyr": "Gyr",
}
INSTRUCTION = (
    "Read the supplied NASA Exoplanet Archive profile. Answer the question with the catalog "
    "value, units, and reported uncertainties. Identify limits and missing information."
)


def number(value):
    # Keep the source number's precision, including very small orbital-period errors.
    return str(value).removesuffix(".0")


def answer(field, measurement):
    label = field.replace("_", " ")
    if field == "stellar_age":
        label = "host star age"
    elif field == "host_star_temperature":
        label = "host star effective temperature"
    value = measurement["value"]
    if value is None:
        return f"The profile gives no value for {label}."

    flag = measurement["limit_flag"]
    # In pscomppars the display strings for flags +1 and -1 use < and >, respectively.
    relation = {0: "is", 1: "has an upper limit of", -1: "has a lower limit of", None: "is"}[flag]
    quantity = number(value)
    upper = measurement["upper_uncertainty"]
    lower = measurement["lower_uncertainty"]
    note = ""
    if upper is None and lower is None:
        note = " The profile reports no uncertainty."
    elif upper is None:
        note = (f" The lower uncertainty is {number(lower)} in the same units."
                " The upper uncertainty is unreported.")
    elif lower is None:
        note = (f" The upper uncertainty is +{number(upper)} in the same units."
                " The lower uncertainty is unreported.")
    elif upper == -lower:
        quantity += f" ± {number(upper)}"
    else:
        quantity += f" (+{number(upper)}/{number(lower)})"

    unit = UNITS[measurement["unit"]]
    if flag is None:
        note += " The profile does not specify whether the value is a limit."
    return f"The reported {label} {relation} {quantity} {unit}.{note}"


def check_answer(text, measurement):
    """Check that the rendered number(s) and unit still match the profile."""
    value = measurement["value"]
    expected = []
    if value is not None:
        expected.append(value)
        upper = measurement["upper_uncertainty"]
        lower = measurement["lower_uncertainty"]
        if upper is not None:
            expected.append(upper)
        if lower is not None and (upper is None or lower != -upper):
            expected.append(lower)
        if UNITS[measurement["unit"]] not in text:
            raise ValueError(f"Missing catalog unit in answer: {text}")
    numbers = re.findall(r"[+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", text)
    if [float(n) for n in numbers] != expected:
        raise ValueError(f"Answer disagrees with profile: {text}")


def build(profiles_path, output_path):
    with profiles_path.open(encoding="utf-8") as source:
        profiles = sorted(map(json.loads, source), key=lambda profile: profile["planet_name"])
    names = {profile["planet_name"] for profile in profiles}
    if len(profiles) != EXPECTED_PLANETS or len(names) != len(profiles):
        raise ValueError(f"Expected {EXPECTED_PLANETS} unique planets in the locked cohort")

    # Rotate the target field in name order so the nine questions get equal coverage
    # (within one example). Keep rows with missing values in the rotation.
    targets = [(field, group) for group in FIELD_GROUPS for field in group]
    # Publish only after all rows have been rendered successfully.
    with TemporaryDirectory(dir=output_path.parent) as directory:
        staged = Path(directory) / output_path.name
        with staged.open("w", encoding="utf-8") as writer:
            for index, profile in enumerate(profiles):
                name = profile["planet_name"]
                if profile["split"] != "training":
                    raise ValueError(f"Unexpected split for {name}")
                field, group = targets[index % len(targets)]
                evidence = {key: profile["measurements"][key] for key in group}
                packet = json.dumps(evidence, ensure_ascii=False, allow_nan=False)
                question = QUESTIONS[field].format(name=name)
                prompt = f"{question}\n\nNASA catalog excerpt for {name}\n{packet}"
                response = answer(field, evidence[field])
                check_answer(response, evidence[field])
                messages = [
                    {"role": "system", "content": INSTRUCTION},
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": response},
                ]
                writer.write(json.dumps({"messages": messages}, ensure_ascii=False) + "\n")
        staged.replace(output_path)
    print(f"Wrote {len(profiles):,} factual examples to {output_path}")


if __name__ == "__main__":
    build(TRAINING / "planet_profiles.jsonl", TRAINING / "factual_examples.jsonl")
