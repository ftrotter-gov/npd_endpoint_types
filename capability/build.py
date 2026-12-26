"""Generate the draft FHIR R4 resources from the NPD catalog and FHIR Shorthand."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT.parent / "endpoint_types.json"
OUTPUT = ROOT / "fsh-generated" / "resources"


def _display(code):
    # Expand recurring abbreviations without maintaining a second list of service codes.
    words = {
        "davinci": "Da Vinci", "cdex": "CDex", "pdex": "PDex", "to": "to",
        "and": "and", "of": "of", "at": "at", "bluebutton": "Blue Button",
        "rtpbc": "Real-Time Pharmacy Benefit Check —", "qpackage": "Questionnaire Package",
        "attachsubmit": "Attachment Submission", "sync": "Synchronous", "async": "Asynchronous",
    }
    acronyms = "fhir crd dtr pas carin cms uv smart adt eob ihe xca xcpd xds pix pdq xdr mhd"
    words.update({a: a.upper() for a in acronyms.split()})
    parts = code.replace("_endpoint", "").split("_")
    return " ".join("ITI-" + p[3:] if re.fullmatch(r"iti[0-9]+", p)
                    else words.get(p, p.capitalize()) for p in parts)


def catalog_fsh():
    rows = json.loads(CATALOG.read_text(encoding="utf-8"))
    names = set()
    lines = [
        "CodeSystem: NpdEndpointCapabilityCS",
        "Id: npd-endpoint-capability",
        'Title: "NPD Endpoint Capability Codes"',
        'Description: "Service codes from endpoint_types.json. Advertised versions and profiles are separate qualifiers."',
        "* ^status = #draft",
        "* ^experimental = true",
        "* ^caseSensitive = true",
        "* ^content = #complete",
    ]
    for row in rows:
        code = row["type"]
        if not re.fullmatch(r"[a-z][a-z0-9_]*", code) or code in names:
            raise ValueError(f"Invalid or duplicate NPD service code {code!r}")
        names.add(code)
        # Use the catalog description as the definition. The identifier is stable.
        definition = json.dumps(row["documentation"], ensure_ascii=False)
        lines.append(f'* #{code} "{_display(code)}" {definition}')
    return "\n".join(lines) + "\n"


def main():
    with tempfile.TemporaryDirectory() as directory:
        project = Path(directory)
        shutil.copyfile(ROOT / "sushi-config.yaml", project / "sushi-config.yaml")
        shutil.copytree(ROOT / "input", project / "input")
        (project / "input/fsh/catalog.fsh").write_text(catalog_fsh(), encoding="utf-8")
        subprocess.run(["sushi", "build", ".", "-l", "warn"], cwd=project, check=True)
        generated = project / "fsh-generated/resources"
        OUTPUT.mkdir(parents=True, exist_ok=True)
        for path in generated.glob("*.json"):
            shutil.copyfile(path, OUTPUT / path.name)


if __name__ == "__main__":
    main()
