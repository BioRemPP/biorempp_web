"""Transcribe all percentage DCPIP observations from the workbook's Julia sheet."""

import json
import re
from collections import Counter
from pathlib import Path

import openpyxl


HERE = Path(__file__).resolve().parent
WORKBOOK_PATH = HERE.parent / "DCPIP .xlsx"
DCPIP_DIR = HERE.parent.parent.parent / "cons_model" / "dcpips"
OUTPUT_PATH = HERE / "julia_dcpip_measurements_normalized.json"
SHEET_NAME = "Júlia"
BLOCK_START_COLUMNS = (1, 10, 19, 28)
TREATMENT_CODES = ("PL1", "PL2", "PP1", "PP2")
TREATMENTS = [
    {"code": "PL1", "petroleum_type": "leve", "source_id": 1, "source_origin": "nosso", "description": "Petroleo leve, fonte 1."},
    {"code": "PL2", "petroleum_type": "leve", "source_id": 2, "source_origin": "patricia", "description": "Petroleo leve, fonte 2."},
    {"code": "PP1", "petroleum_type": "pesado", "source_id": 1, "source_origin": "nosso", "description": "Petroleo pesado, fonte 1."},
    {"code": "PP2", "petroleum_type": "pesado", "source_id": 2, "source_origin": "patricia", "description": "Petroleo pesado, fonte 2."},
]


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def taxon_lookup():
    source = load_json(DCPIP_DIR / "dcpips_measurements_by_isolate.json")
    return {row["isolate_code"]: row.get("taxon") for row in source["isolates"]}


def cell_text(value):
    return str(value).strip() if value is not None else ""


def section_label(ws, row, col, section_number):
    for candidate_row in range(max(1, row - 4), row):
        value = cell_text(ws.cell(candidate_row, col).value)
        if "dcpip" in value.casefold() or "repeti" in value.casefold():
            return value
    return f"Bloco da aba Julia {section_number}"


def slug(text):
    value = text.casefold().encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-z0-9]+", "_", value).strip("_")
    return value or "bloco"


def main():
    workbook_values = openpyxl.load_workbook(WORKBOOK_PATH, data_only=True, read_only=False)
    workbook_formulas = openpyxl.load_workbook(WORKBOOK_PATH, data_only=False, read_only=False)
    ws = workbook_values[SHEET_NAME]
    ws_formula = workbook_formulas[SHEET_NAME]
    taxa = taxon_lookup()
    measurements = []
    exclusions = Counter()
    sections = []
    current = [None] * len(BLOCK_START_COLUMNS)
    section_number = 0

    for row in range(1, ws.max_row + 1):
        # A control row starts a new table section for each treatment block.
        for block_index, start_col in enumerate(BLOCK_START_COLUMNS):
            label = cell_text(ws.cell(row, start_col).value).casefold()
            if label == "controle":
                if block_index == 0:
                    section_number += 1
                    label_text = section_label(ws, row, start_col, section_number)
                    source_block = f"sheet_julia_{section_number:02d}_{slug(label_text)}"
                    sections.append({"source_block": source_block, "sheet_section_label": label_text, "control_row": row})
                else:
                    source_block = sections[-1]["source_block"]
                current[block_index] = {"source_block": source_block, "control_row": row}
                continue

            context = current[block_index]
            if context is None or row <= context["control_row"]:
                continue

            isolate = cell_text(ws.cell(row, start_col).value)
            if not re.fullmatch(r"[A-Za-z0-9-]+", isolate) or isolate.casefold() == "controle":
                continue

            code = TREATMENT_CODES[block_index]
            taxon_value = taxa.get(isolate)
            for replicate in range(1, 4):
                value_col = start_col + 3 + replicate
                value = ws.cell(row, value_col).value
                formula_value = ws_formula.cell(row, value_col).value
                if value is None or (isinstance(value, str) and not value.strip()):
                    exclusions["blank"] += 1
                    continue
                if isinstance(value, str) and value.startswith("#"):
                    exclusions["formula_or_cell_error"] += 1
                    continue
                try:
                    numeric = float(value)
                except (TypeError, ValueError):
                    exclusions["non_numeric"] += 1
                    continue
                if numeric <= 0:
                    exclusions["nonpositive"] += 1
                    continue
                record = {
                    "isolate_code": isolate,
                    "taxon": taxon_value,
                    "source_label": f"{isolate} - {taxon_value}" if taxon_value else isolate,
                    "treatment": code,
                    "replicate": replicate,
                    "value": numeric,
                    "source_block": context["source_block"],
                }
                if isinstance(formula_value, str) and formula_value.startswith("="):
                    record["source_cell"] = ws.cell(row, value_col).coordinate
                measurements.append(record)

    payload = {
        "schema_version": "1.0",
        "document_type": "dcpip_measurements_normalized",
        "experiment": {
            "name": "dcpip_julia_workbook_transcription",
            "assay": "DCPIP",
            "metric_name": "percentual",
            "unit": "%",
            "source_note": "Transcricao de todos os blocos da aba 'Júlia' do arquivo DCPIP .xlsx, conforme orientacao de proveniencia do usuario.",
            "replicate_policy": "As tres colunas percentuais por tratamento foram registradas como replicatas; a coluna-resumo 'media' nao foi tratada como replicata.",
            "missing_value_policy": "Celulas vazias foram omitidas dos registros, sem imputacao de zero.",
            "nonpositive_value_policy": "Valores iguais ou inferiores a zero foram omitidos.",
            "error_value_policy": "Erros de formula/celula e valores nao numericos foram omitidos.",
            "control_policy": "Linhas de controle foram usadas para identificar os blocos, mas nao entraram como isolados.",
            "decimal_policy": "Os valores numericos armazenados no XLSX foram preservados em ponto decimal JSON.",
            "taxon_policy": "Taxons foram preenchidos somente quando disponiveis na transcricao DCPIP preexistente; caso contrario, null.",
            "source_sheet": SHEET_NAME,
            "source_sections": sections,
            "excluded_counts": dict(exclusions),
        },
        "treatments": TREATMENTS,
        "measurements": measurements,
    }
    OUTPUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Sheet: {SHEET_NAME}; source sections: {len(sections)}")
    print(f"Measurements retained: {len(measurements)}; isolates: {len({m['isolate_code'] for m in measurements})}")
    print(f"Exclusions: {dict(exclusions)}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
