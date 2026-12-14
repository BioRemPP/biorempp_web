from __future__ import annotations

import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "KEGG_MAPPER_INPUTS"
INPUTS = {
    "aliphatic_kegg_mapper_input.txt": HERE / "aliphatic_consortium.txt",
    "polyaromatic_kegg_mapper_input.txt": HERE / "polyaromatic_consortium.txt",
    "negative_control_kegg_mapper_input.txt": HERE / "negative_control_consortium.txt",
}
KO_PATTERN = re.compile(r"K\d{5}")


def parse_ko_records(path: Path) -> list[tuple[str, list[str]]]:
    records: list[tuple[str, list[str]]] = []
    header: str | None = None
    kos: list[str] = []

    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(">"):
            if header is not None:
                records.append((header, kos))
            header, kos = line[1:].strip(), []
            if not header:
                raise ValueError(f"Empty isolate header in {path}")
            continue
        if header is None:
            raise ValueError(f"KO appears before the first isolate header in {path}")
        if not KO_PATTERN.fullmatch(line):
            raise ValueError(f"Invalid KO {line!r} in {path}")
        kos.append(line)

    if header is not None:
        records.append((header, kos))
    if not records or any(not kos for _, kos in records):
        raise ValueError(f"No KO records found for one or more isolates in {path}")
    return records


def convert_file(source: Path, destination: Path) -> tuple[int, int]:
    records = parse_ko_records(source)
    output_lines: list[str] = []
    ko_count = 0

    for organism, kos in records:
        output_lines.append(f"# {organism}")
        output_lines.extend(f"gene{index}\t{ko}" for index, ko in enumerate(kos, 1))
        output_lines.append("")
        ko_count += len(kos)

    destination.write_text("\n".join(output_lines), encoding="utf-8", newline="\n")
    return len(records), ko_count


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for output_name, source in INPUTS.items():
        isolates, ko_rows = convert_file(source, OUTPUT / output_name)
        print(f"{output_name}: {isolates} isolates, {ko_rows} gene-KO rows")


if __name__ == "__main__":
    main()
