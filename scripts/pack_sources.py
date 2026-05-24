#!/usr/bin/env python3
"""Bundle the source files of a CooSpace test into a single zip.

Given the meta-question YAML, this collects the YAML itself plus every code
snippet it references (the `file:` fields) into `<topic>_source.zip`, so the
author keeps the editable originals alongside the importable CooSpace zip.

Usage:
    python3 pack_sources.py <yaml_path> [output_dir]

The zip mirrors the on-disk layout (YAML at the root, snippets under their
relative paths) so it can be unzipped and re-run through make_coospace_test.py
without changes. One zip per topic; if the YAML has multiple topics, each gets
its own `<topic>_source.zip`.
"""

import os
import sys
import zipfile

from ruamel.yaml import YAML


def collect_sources(yaml_path, output_dir="."):
    yaml = YAML()
    with open(yaml_path, "r", encoding="utf-8") as f:
        qbank = yaml.load(f.read())

    yaml_dir = os.path.dirname(os.path.abspath(yaml_path))
    yaml_name = os.path.basename(yaml_path)
    written = []

    for topic in qbank.get("topics", []):
        topic_name = topic["topic"]
        out_zip = os.path.join(output_dir, f"{topic_name}_source.zip")
        with zipfile.ZipFile(out_zip, "w",
                             compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as zf:
            # The YAML at the archive root.
            zf.write(yaml_path, yaml_name)
            # Every snippet referenced by a question in this topic.
            seen = set()
            for q in topic.get("questions", []):
                rel = q.get("file")
                if not rel or rel in seen:
                    continue
                seen.add(rel)
                src = os.path.join(yaml_dir, rel)
                if os.path.exists(src):
                    zf.write(src, rel)
                else:
                    print(f"  ⚠ snippet not found, skipped: {rel}")
        written.append(out_zip)
        print(f"  ✅ {out_zip}")

    return written


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    collect_sources(sys.argv[1], out_dir)
