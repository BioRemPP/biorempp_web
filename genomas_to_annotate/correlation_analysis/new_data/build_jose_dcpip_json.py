"""Build a source-specific DCPIP transcription for the Jose table image.

The displayed percentage triplicates are sourced from the existing checked
transcriptions. This script selects only isolate rows visible in the image,
keeps original and 2025-04-17 repeat records separate, and omits blank or
non-positive replicate values.
"""

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
DCPIP_DIR = PROJECT / "cons_model" / "dcpips"
OUTPUT = HERE / "jose_dcpip_measurements_normalized.json"

ORIGINAL_ISOLATES = {
    "BD145", "BD147", "BD160", "BD163", "BD161", "BD164", "BD151",
    "BD158", "BD143", "BD162", "BD152", "BD165", "BD117", "CB13",
    "BD107", "E7", "BD1", "BD166", "BD120", "BD132",
}
REPEAT_ISOLATES = {
    "BD165", "BD147", "BD144", "BD151", "BD158", "BD152", "BD137",
    "BD166", "BD139", "BD117", "BD1",
}


def read_json(name):
    return json.loads((DCPIP_DIR / name).read_text(encoding="utf-8"))


def main():
    original = read_json("dcpips_measurements_by_isolate.json")
    repeated = read_json("dcpips_repeated_consolidated_measurements_by_record.json")
    treatments = original["treatments"]
    output_records = []
    excluded_blank = 0
    excluded_nonpositive = 0

    sources = [
        ("tabela_original", original["isolates"], ORIGINAL_ISOLATES),
        ("repeticao_2025-04-17", repeated["records"], REPEAT_ISOLATES),
    ]
    for source_block, records, selected in sources:
        for record in records:
            isolate = record["isolate_code"]
            if isolate not in selected:
                continue
            for treatment in treatments:
                code = treatment["code"]
                for replicate, value in enumerate(record["measurements"][code], start=1):
                    if value is None:
                        excluded_blank += 1
                        continue
                    if value <= 0:
                        excluded_nonpositive += 1
                        continue
                    row = {
                        "isolate_code": isolate,
                        "taxon": record["taxon"],
                        "source_label": record["source_label"],
                        "treatment": code,
                        "replicate": replicate,
                        "value": value,
                        "source_block": source_block,
                    }
                    if record.get("record_id"):
                        row["record_id"] = record["record_id"]
                    output_records.append(row)

    payload = {
        "schema_version": "1.0",
        "document_type": "dcpip_measurements_normalized",
        "experiment": {
            "name": "dcpip_tabela_jose_transcricao",
            "assay": "DCPIP",
            "metric_name": "percentual",
            "unit": "%",
            "source_note": "Transcricao dos resultados percentuais visiveis na tabela de Jose fornecida como imagem.",
            "replicate_policy": "As tres colunas percentuais por tratamento foram registradas como replicatas; a coluna-resumo 'media' nao foi repetida como observacao.",
            "missing_value_policy": "Replicatas em branco foram omitidas dos registros; nao foram convertidas em zero.",
            "nonpositive_value_policy": "Resultados iguais ou inferiores a zero foram omitidos, conforme solicitado.",
            "control_policy": "Linhas identificadas como controle foram excluidas; somente isolados foram transcritos.",
            "decimal_policy": "Virgulas decimais foram convertidas para ponto decimal numerico.",
            "source_blocks": [
                "tabela_original: blocos PL1, PL2, PP1 e PP2 visiveis na imagem.",
                "repeticao_2025-04-17: blocos de repeticao de petroleo leve e pesado visiveis na imagem.",
            ],
            "excluded_blank_replicates": excluded_blank,
            "excluded_nonpositive_replicates": excluded_nonpositive,
        },
        "treatments": treatments,
        "measurements": output_records,
    }
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(output_records)} measurements)")
    print(f"Excluded blank: {excluded_blank}; non-positive: {excluded_nonpositive}")


if __name__ == "__main__":
    main()
