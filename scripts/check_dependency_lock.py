"""Check that each active direct dependency has an exact, compatible lock pin."""
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version


def read_requirements(path):
    for line in path.read_text().splitlines():
        entry = line.partition("#")[0].strip()
        if entry:
            requirement = Requirement(entry)
            if requirement.marker is None or requirement.marker.evaluate():
                yield requirement


def main():
    root = Path(__file__).resolve().parents[1]
    pins = {}
    for requirement in read_requirements(root / "requirements.txt"):
        specs = list(requirement.specifier)
        name = canonicalize_name(requirement.name)
        if (
            requirement.url or len(specs) != 1 or specs[0].operator != "=="
            or "*" in specs[0].version or name in pins
        ):
            raise SystemExit(f"Expected one exact lock pin for {requirement.name}: {requirement}")
        pins[name] = Version(specs[0].version)

    mismatches = []
    for requirement in read_requirements(root / "requirements.in"):
        pinned = pins.get(canonicalize_name(requirement.name))
        if requirement.url or pinned is None or not requirement.specifier.contains(pinned):
            mismatches.append(f"{requirement}: locked version is {pinned or 'missing'}")
    if mismatches:
        raise SystemExit("Update requirements.txt to match requirements.in:\n" + "\n".join(mismatches))


if __name__ == "__main__":
    main()
