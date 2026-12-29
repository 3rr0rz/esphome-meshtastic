"""Regenerate the bundled nanopb files from the firmware's pinned protobufs."""

import argparse
from importlib.metadata import version
from pathlib import Path
import re
import subprocess
import sys
import sysconfig
import tempfile

import grpc_tools
import nanopb

PROTOBUF_COMMIT = "65c3d2893dae5685ac835695d998d217d541bf6d"
SCHEMAS = """admin apponly atak cannedmessages channel clientonly config connection_status
device_ui deviceonly field_metadata interdevice localonly mesh module_config mqtt paxcount
portnums powermon remote_hardware rtttl storeforward telemetry xmodem""".split()
DESTINATION = Path(__file__).resolve().parents[1] / "components" / "meshtastic"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="checkout of meshtastic/protobufs")
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    source = args.source.resolve()
    commit = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != PROTOBUF_COMMIT:
        parser.error(f"expected protobuf commit {PROTOBUF_COMMIT}, got {commit}")
    if version("nanopb") != "0.4.9.1":
        parser.error("nanopb 0.4.9.1 is required")
    plugin = Path(sysconfig.get_path("scripts")) / (
        "protoc-gen-nanopb.exe" if sys.platform == "win32" else "protoc-gen-nanopb"
    )
    includes = [source, Path(nanopb.__file__).parent / "generator/proto",
                Path(grpc_tools.__file__).parent / "_proto"]
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run(
            [sys.executable, "-m", "grpc_tools.protoc", *[f"-I{p}" for p in includes],
             f"--plugin=protoc-gen-nanopb={plugin}", f"--nanopb_out={temp}",
             *[f"meshtastic/{name}.proto" for name in SCHEMAS]],
            cwd=source, check=True,
        )
        changed = []
        for name in SCHEMAS:
            for ext, target_ext in (("h", "h"), ("c", "cpp")):
                data = (Path(temp) / "meshtastic" / f"{name}.pb.{ext}").read_bytes()
                data = re.sub(rb'(?m)^#include "meshtastic/', b'#include "', data)
                data = b"\n".join(line.rstrip() for line in data.splitlines()).rstrip() + b"\n"
                target = DESTINATION / f"{name}.pb.{target_ext}"
                if not target.exists() or target.read_bytes().replace(b"\r\n", b"\n") != data:
                    changed.append(target.name)
                    if not args.check:
                        target.write_bytes(data)
        if args.check and changed:
            print("Files differ:", ", ".join(changed))
            return 1
        print(f"{'Checked' if args.check else 'Updated'} {len(SCHEMAS)} schemas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
