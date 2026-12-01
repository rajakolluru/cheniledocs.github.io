#!/usr/bin/env python3
"""Keep the website's stable version on published Maven Central artifacts."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

CENTRAL = "https://repo.maven.apache.org/maven2/org/chenile/chenile-parent"
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
CONFIG = Path(__file__).resolve().parents[1] / "_config.yml"


def validate_version(value):
    if not VERSION.fullmatch(value):
        raise ValueError(f"Expected a stable x.y.z version, got {value!r}")
    return value


def read_version(text, key):
    values = re.findall(rf'^{key}:\s*["\x27]?([0-9]+\.[0-9]+\.[0-9]+)["\x27]?\s*$',
                        text, re.MULTILINE)
    if len(values) != 1:
        raise ValueError(f"_config.yml must declare exactly one {key} as x.y.z")
    return validate_version(values[0])


def latest_release():
    metadata = fetch_xml(f"{CENTRAL}/maven-metadata.xml")
    release = metadata.findtext("versioning/release")
    if not release:
        raise ValueError("Maven Central metadata does not declare a release")
    return validate_version(release)


def fetch_xml(url):
    # curl uses the platform's certificate store, including on macOS Python installs.
    result = subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location",
                             "--max-time", "30", url], check=True, capture_output=True)
    return ET.fromstring(result.stdout)


def verify_published(version):
    validate_version(version)
    url = f"{CENTRAL}/{version}/chenile-parent-{version}.pom"
    pom = fetch_xml(url)
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    if (pom.findtext("m:groupId", namespaces=ns) != "org.chenile"
            or pom.findtext("m:artifactId", namespaces=ns) != "chenile-parent"
            or pom.findtext("m:version", namespaces=ns) != version):
        raise ValueError(f"Central did not return the expected chenile-parent:{version} POM")


def update(config, requested=None, check=False):
    text = config.read_text()
    stable = read_version(text, "stable_version")
    read_version(text, "development_version")
    if re.search(r"^maven_version:", text, re.MULTILINE):
        raise ValueError("Remove legacy maven_version; use stable_version and development_version")
    if check:
        target = stable
    elif requested:
        target = validate_version(requested)
    else:
        target = latest_release()
    verify_published(target)
    if check:
        print(f"Stable Chenile {stable} is published on Maven Central")
    elif stable == target:
        print(f"stable_version already at {stable}; development_version unchanged")
    else:
        config.write_text(re.sub(r"^stable_version:.*$", f'stable_version: "{target}"', text,
                                 count=1, flags=re.MULTILINE))
        print(f"stable_version: {stable} -> {target}; development_version unchanged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", nargs="?", help="explicit published x.y.z version")
    parser.add_argument("--check", action="store_true", help="verify configured stable without changing it")
    args = parser.parse_args()
    if args.check and args.version:
        parser.error("--check does not accept a version")
    try:
        update(CONFIG, args.version, args.check)
    except Exception as error:
        print(f"Release version check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
