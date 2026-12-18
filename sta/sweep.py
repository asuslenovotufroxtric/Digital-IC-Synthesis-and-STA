"""Generate single-constraint sweeps and collect worst-path Tempus results."""

import argparse
import csv
from decimal import Decimal
import os
from pathlib import Path
import re
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
SWEEPS = (
    (
        "register_to_register", "clock_period", "create_clock -name clk -period ",
        ("2.00", "1.50", "1.00", "0.80", "0.60"),
    ),
    (
        "input_to_register", "max_input_delay", "set_input_delay -max ",
        ("0.05", "0.10", "0.20", "0.30", "0.40"),
    ),
    (
        "register_to_output", "max_output_delay", "set_output_delay -max ",
        ("0.10", "0.20", "0.30", "0.40", "0.50"),
    ),
)
NUMBER = r"[+-]?\d+(?:\.\d+)?"
FIELDS = (
    "path_group", "constraint", "constraint_ns", "startpoint", "endpoint",
    "arrival_ns", "required_ns", "slack_ns", "status",
)
ROUNDING_TOLERANCE = Decimal("0.001")


def prepare(output):
    baseline = (HERE / "baseline.sdc").read_text(encoding="utf-8").splitlines()
    output.mkdir(parents=True)
    cases = []
    for group, constraint, prefix, values in SWEEPS:
        candidates = [index for index, line in enumerate(baseline) if line.startswith(prefix)]
        if len(candidates) != 1:
            raise ValueError(f"Expected one baseline constraint for {constraint}")
        index = candidates[0]
        original = re.match(rf"({NUMBER})(\s+.+)", baseline[index][len(prefix):])
        if original is None:
            raise ValueError(f"Invalid baseline constraint for {constraint}")
        for value in values:
            case_dir = output / f"{constraint}_{value}"
            case_dir.mkdir()
            sdc = case_dir / "constraints.sdc"
            lines = baseline.copy()
            lines[index] = prefix + value + original[2]
            sdc.write_text("\n".join(lines) + "\n", encoding="utf-8")
            saved = sdc.read_text(encoding="utf-8").splitlines()
            if saved[index] != lines[index] or saved[:index] + saved[index + 1:] != (
                baseline[:index] + baseline[index + 1:]
            ):
                raise ValueError(f"Constraint verification failed for {case_dir.name}")
            cases.append((group, constraint, value, sdc))
    return cases


def parse_path(report):
    text = report.read_text(encoding="utf-8")
    header = re.search(rf"^Path 1:\s+(MET|VIOLATED)\s+\(({NUMBER})\s+ns\)", text, re.M)
    if header is None:
        raise ValueError("Missing Path 1 status or expected ns units")
    path = re.split(r"^Path \d+:", text[header.end():], maxsplit=1, flags=re.M)[0]

    def field(pattern):
        match = re.search(pattern, path, re.M)
        if match is None:
            raise ValueError(f"Missing field matching {pattern}")
        return match[1]

    status, headline_slack = header.groups()
    start = field(r"^\s*Startpoint:\s+\([RF]\)\s+(\S+)")
    end = field(r"^\s*Endpoint:\s+\([RF]\)\s+(\S+)")
    required = field(rf"^\s*Required Time:=\s+({NUMBER})")
    slack = field(rf"^\s*Slack:=\s+({NUMBER})")
    # Use the final endpoint row so the arrival includes any preceding path arcs.
    endpoint_rows = re.findall(
        rf"^[ \t]*{re.escape(end)}[ \t]+[^\n]*[ \t]({NUMBER})[ \t]*$", path, re.M
    )
    if not endpoint_rows:
        raise ValueError(f"Missing arrival at {end}")
    arrival = endpoint_rows[-1]
    reported = Decimal(slack)
    residual = abs(Decimal(required) - Decimal(arrival) - reported)
    if residual > ROUNDING_TOLERANCE or reported != Decimal(headline_slack):
        raise ValueError("Inconsistent required time, arrival, or reported slack")
    if (status == "MET" and reported < 0) or (status == "VIOLATED" and reported > 0):
        raise ValueError("Slack sign disagrees with reported status")
    return start, end, arrival, required, slack, status


def run_cases(cases, executable, library, netlist, results):
    rows = []
    for group, constraint, value, sdc in cases:
        env = dict(os.environ, STA_LIBRARY=str(library), STA_NETLIST=str(netlist),
                   STA_CONSTRAINTS=str(sdc), STA_PATH_GROUP=group)
        with (sdc.parent / "tempus.log").open("w", encoding="utf-8") as log:
            result = subprocess.run(
                [executable, "-stylus", "-files", str(HERE / "run_timing.tcl")],
                cwd=sdc.parent, env=env, stdout=log, stderr=subprocess.STDOUT,
                check=False,
            )
        if result.returncode:
            raise ValueError(f"Tempus exited with status {result.returncode} in {sdc.parent}")
        try:
            rows.append((group, constraint, value, *parse_path(sdc.parent / "timing.rpt")))
        except (OSError, ValueError) as error:
            raise ValueError(f"{sdc.parent}: {error}") from error

    with results.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for command in ("prepare", "run"):
        mode = modes.add_parser(command)
        mode.add_argument("--output", type=Path, required=True)
        if command == "run":
            mode.add_argument("--library", type=Path, required=True)
            mode.add_argument("--netlist", type=Path, required=True)
            mode.add_argument("--tempus", default="tempus")
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        if args.mode == "run":
            executable = shutil.which(args.tempus)
            if executable is None:
                raise ValueError(f"Tempus executable not found: {args.tempus}")
            executable = str(Path(executable).resolve())
            for path in (args.library, args.netlist):
                if not path.is_file():
                    raise ValueError(f"Required input not found: {path}")
        cases = prepare(output)
        print(f"Verified {len(cases)} constraint sets in {output}")
        if args.mode == "run":
            results = output / "results.csv"
            run_cases(cases, executable, args.library.resolve(), args.netlist.resolve(), results)
            print(f"Wrote {len(cases)} timing results to {results}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
