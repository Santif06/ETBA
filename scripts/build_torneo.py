#!/usr/bin/env python3
"""Build and validate the public tournament JSON from a Google Sheets export."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import tempfile
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEAMS_SHEET = "BRIAN - EQUIPOS"
FIXTURE_SHEET = "BRIAN - FIXTURE"
STANDINGS_SHEET = "BRIAN - TABLAS DE POSICIONES"
REQUIRED_SHEETS = (TEAMS_SHEET, FIXTURE_SHEET, STANDINGS_SHEET)
TEAM_ROWS = range(7, 21)
TEAM_COLUMNS = ("id", "nombre", "zona", "jugadores", "estado")
TABLE_SECTIONS = (
    ("zonaA", 6, 7, 13, "ZONA A"),
    ("zonaB", 17, 18, 24, "ZONA B"),
    ("general", 28, 29, 42, "TABLA GENERAL"),
)
TABLE_FIELDS = {
    "POS": "pos",
    "EQUIPO": "equipo",
    "PG": "pg",
    "PE": "pe",
    "PP": "pp",
    "GF": "gf",
    "GC": "gc",
    "DG": "dg",
    "PUNTOS": "puntos",
    "CLASIF": "clasif",
    "IGUALDAD": "igualdad",
    "MARCAIGUALDAD": "igualdad",
    "EMPATE": "igualdad",
    "DESEMPATE": "igualdad",
}
TABLE_REQUIRED_FIELDS = {
    "pos",
    "equipo",
    "pg",
    "pe",
    "pp",
    "gf",
    "gc",
    "dg",
    "puntos",
    "clasif",
}
FIXTURE_FIELDS = {
    "IDPARTIDO": "id",
    "FECHA": "fecha",
    "ZONA": "zona",
    "SECTOR": "zona",
    "LOCAL": "local",
    "GL": "gl",
    "GV": "gv",
    "VISITANTE": "visitante",
    "ESTADO": "estado",
    "MVP": "mvp",
}
FIXTURE_REQUIRED_FIELDS = {
    "IDPARTIDO",
    "FECHA",
    "LOCAL",
    "GL",
    "GV",
    "VISITANTE",
    "ESTADO",
}


class InputError(Exception):
    """Raised when the workbook cannot be converted into a valid tournament."""


def is_blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def clean_text(value: Any) -> str | None:
    if is_blank(value):
        return None
    return str(value).strip()


def clean_mvp(value: Any) -> str | None:
    text = clean_text(value)
    if text is None:
        return None
    if "|" in text:
        return text.split("|", maxsplit=1)[0].strip() or None
    return text


def json_value(value: Any) -> Any:
    """Normalize common Excel values while preserving the original cell data."""
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, float):
        if not math.isfinite(value):
            return None
        if value.is_integer():
            return int(value)
    return value


def numeric_value(value: Any) -> int | float | None:
    if isinstance(value, bool) or is_blank(value):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        try:
            number = float(value.strip())
        except ValueError:
            return None
    else:
        return None
    if not math.isfinite(number):
        return None
    return int(number) if number.is_integer() else number


def header_key(value: Any) -> str:
    text = clean_text(value) or ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def find_header(
    rows: Any, required_fields: set[str], field_map: dict[str, str], sheet_name: str
) -> tuple[int, dict[str, int]]:
    for row_index, row in enumerate(rows, start=1):
        columns: dict[str, int] = {}
        found_fields: set[str] = set()
        for column_index, value in enumerate(row):
            key = header_key(value)
            if key in field_map:
                field = field_map[key]
                columns.setdefault(field, column_index)
                found_fields.add(key)
        if required_fields.issubset(found_fields):
            return row_index, columns
    expected = ", ".join(sorted(required_fields))
    raise InputError(
        f"La hoja {sheet_name!r} no contiene un encabezado reconocible "
        f"(columnas requeridas: {expected})."
    )


def read_teams(worksheet: Any) -> list[dict[str, Any]]:
    """Read only the team data rows and columns specified by the workbook contract."""
    teams: list[dict[str, Any]] = []
    rows = worksheet.iter_rows(
        min_row=TEAM_ROWS.start,
        max_row=TEAM_ROWS.stop - 1,
        min_col=1,
        max_col=5,
        values_only=True,
    )
    for row in rows:
        if all(is_blank(value) for value in row):
            continue
        team = {
            field: clean_text(value) if field in {"id", "nombre", "zona", "estado"} else json_value(value)
            for field, value in zip(TEAM_COLUMNS, row)
        }
        team["escuelaTecnica"] = None
        teams.append(team)
    return teams


def read_fixture(worksheet: Any) -> tuple[list[dict[str, Any]], list[str]]:
    """Read match rows, updating column mappings at each repeated date header."""
    rows = worksheet.iter_rows(min_row=1, max_col=9, values_only=True)
    _, initial_columns = find_header(
        rows, FIXTURE_REQUIRED_FIELDS, FIXTURE_FIELDS, "FIXTURE"
    )
    if "zona" not in initial_columns:
        raise InputError("La hoja FIXTURE requiere una columna ZONA o SECTOR.")
    matches: list[dict[str, Any]] = []
    warnings: list[str] = []
    columns: dict[str, int] | None = None
    # Columns beyond MVP belong to auxiliary content and are intentionally ignored.
    for row_number, row in enumerate(
        worksheet.iter_rows(min_row=1, max_col=9, values_only=True), start=1
    ):
        row_headers = {header_key(value) for value in row}
        if FIXTURE_REQUIRED_FIELDS.issubset(row_headers):
            columns = {
                FIXTURE_FIELDS[header_key(value)]: index
                for index, value in enumerate(row)
                if header_key(value) in FIXTURE_FIELDS
            }
            if "zona" not in columns:
                raise InputError(
                    f"FIXTURE fila {row_number}: se requiere ZONA o SECTOR."
                )
            continue
        if columns is None:
            continue
        values = {
            field: row[index] if index < len(row) else None
            for field, index in columns.items()
        }
        if all(is_blank(value) for value in values.values()):
            continue

        # Date-block labels share the ID column but are not match rows.
        match_id = clean_text(values.get("id"))
        if (
            match_id
            and match_id.upper().startswith("FECHA ")
            and all(
                is_blank(value)
                for field, value in values.items()
                if field != "id"
            )
        ):
            continue

        raw_gl = values.get("gl")
        raw_gv = values.get("gv")
        gl = numeric_value(raw_gl)
        gv = numeric_value(raw_gv)
        status = clean_text(values.get("estado"))
        status = status.upper() if status else None

        if (
            status != "FINALIZADO"
            and not is_blank(raw_gl)
            and not is_blank(raw_gv)
        ):
            warnings.append(
                f"FIXTURE fila {row_number}: tiene GL y GV cargados con "
                f"ESTADO {status or 'vacío'}."
            )

        if status == "FINALIZADO" and is_blank(values.get("mvp")):
            warnings.append(
                f"FIXTURE fila {row_number}: partido {match_id or '(sin ID)'} "
                "FINALIZADO sin MVP."
            )
        for field, raw_score, parsed_score in (
            ("GL", raw_gl, gl),
            ("GV", raw_gv, gv),
        ):
            if not is_blank(raw_score) and parsed_score is None:
                warnings.append(
                    f"FIXTURE fila {row_number}: {field} no es un número válido."
                )

        raw_zone = clean_text(values.get("zona"))
        zone_key = (raw_zone or "").strip().upper()
        zone = {
            "ZONA A": "A",
            "ZONA B": "B",
            "INTER ZONAL": "INTERZONAL",
        }.get(zone_key, zone_key or None)
        matches.append(
            {
                "id": match_id,
                "fecha": json_value(values.get("fecha")),
                "zona": zone,
                "local": clean_text(values.get("local")),
                "gl": gl,
                "gv": gv,
                "visitante": clean_text(values.get("visitante")),
                "estado": status,
                "mvp": clean_mvp(values.get("mvp")),
            }
        )
    return matches, warnings


def table_header_columns(header: tuple[Any, ...], section_name: str) -> dict[str, int]:
    columns: dict[str, int] = {}
    for index, value in enumerate(header):
        field = TABLE_FIELDS.get(header_key(value))
        if field:
            columns.setdefault(field, index)
    missing = TABLE_REQUIRED_FIELDS - columns.keys()
    if missing:
        raise InputError(
            f"Encabezado inválido en {section_name}: faltan "
            f"{', '.join(sorted(missing))}."
        )
    return columns


def read_table_section(
    worksheet: Any, header_row: int, first_row: int, last_row: int, section_name: str
) -> list[dict[str, Any]]:
    """Copy one fixed standings range without sorting or recalculating it."""
    header = next(
        worksheet.iter_rows(
            min_row=header_row,
            max_row=header_row,
            min_col=1,
            max_col=10,
            values_only=True,
        )
    )
    columns = table_header_columns(header, section_name)
    entries: list[dict[str, Any]] = []
    for row in worksheet.iter_rows(
        min_row=first_row,
        max_row=last_row,
        min_col=1,
        max_col=10,
        values_only=True,
    ):
        if all(is_blank(value) for value in row):
            continue
        entry: dict[str, Any] = {
            field: json_value(row[index]) if index < len(row) else None
            for field, index in columns.items()
        }
        entry.setdefault("igualdad", None)
        entries.append(entry)
    return entries


def read_tables(worksheet: Any) -> dict[str, list[dict[str, Any]]]:
    return {
        key: read_table_section(worksheet, header_row, first_row, last_row, section)
        for key, header_row, first_row, last_row, section in TABLE_SECTIONS
    }


def validate_tournament(
    teams: list[dict[str, Any]],
    matches: list[dict[str, Any]],
    tables: dict[str, list[dict[str, Any]]],
) -> tuple[list[str], list[str]]:
    """Collect blocking errors and warnings without changing source standings."""
    errors: list[str] = []
    warnings: list[str] = []

    if len(teams) != 14:
        errors.append(f"EQUIPOS debe contener 14 registros; se encontraron {len(teams)}.")

    names: dict[str, str] = {}
    for index, team in enumerate(teams, start=1):
        name = team["nombre"]
        if is_blank(name):
            errors.append(f"EQUIPOS registro {index}: nombre vacío.")
            continue
        normalized_name = name.casefold()
        if normalized_name in names:
            errors.append(
                f"Nombre de equipo duplicado: {names[normalized_name]!r} y {name!r}."
            )
        else:
            names[normalized_name] = name
    known_names = set(names)

    finalized_appearances: dict[str, int] = {}
    for match in matches:
        match_id = match.get("id") or "(sin ID)"
        for side in ("local", "visitante"):
            team_name = match.get(side)
            if is_blank(team_name):
                errors.append(f"Partido {match_id}: {side.upper()} vacío.")
            elif team_name.casefold() not in known_names:
                errors.append(
                    f"Partido {match_id}: {side.upper()} {team_name!r} "
                    "no existe en EQUIPOS."
                )
        if match.get("estado") == "FINALIZADO":
            if match.get("gl") is None or match.get("gv") is None:
                errors.append(
                    f"Partido {match_id}: FINALIZADO requiere GL y GV numéricos válidos."
                )
            for side in ("local", "visitante"):
                name = match.get(side)
                if not is_blank(name):
                    key = name.casefold()
                    finalized_appearances[key] = finalized_appearances.get(key, 0) + 1

    for section, entries in tables.items():
        for entry in entries:
            name = clean_text(entry.get("equipo"))
            if name is None:
                continue
            played_values = [
                numeric_value(entry.get(field)) for field in ("pg", "pe", "pp")
            ]
            if any(value is None for value in played_values):
                continue
            table_count = sum(played_values)
            fixture_count = finalized_appearances.get(name.casefold(), 0)
            if table_count != fixture_count:
                warnings.append(
                    f"{section} ({name}): PG + PE + PP = {table_count}; "
                    f"partidos FINALIZADOS en FIXTURE = {fixture_count}."
                )
            equality = clean_text(entry.get("igualdad"))
            if equality and equality.upper() not in {"NO", "FALSE", "0", "N/A"}:
                warnings.append(
                    f"{section} ({name}): marca de IGUALDAD cargada "
                    f"({equality})."
                )
    return errors, warnings


def default_input_path() -> Path:
    candidates = sorted((PROJECT_ROOT / "imports_local").glob("*.xlsx"))
    if not candidates:
        raise InputError(
            "No se encontró ningún .xlsx en imports_local; indique el archivo de entrada."
        )
    if len(candidates) > 1:
        paths = ", ".join(path.name for path in candidates)
        raise InputError(
            "Hay más de un .xlsx en imports_local; indique cuál usar: " + paths
        )
    return candidates[0]


def build_payload(input_path: Path) -> tuple[dict[str, Any], list[str], list[str]]:
    """Load only required sports sheets and return data plus validation messages."""
    try:
        workbook = load_workbook(input_path, read_only=True, data_only=True)
    except (OSError, BadZipFile, InvalidFileException) as error:
        raise InputError(f"No se pudo abrir {input_path}: {error}") from error

    try:
        missing_sheets = [name for name in REQUIRED_SHEETS if name not in workbook.sheetnames]
        if missing_sheets:
            raise InputError(
                "Faltan hojas requeridas: " + ", ".join(missing_sheets) + "."
            )

        teams = read_teams(workbook[TEAMS_SHEET])
        matches, fixture_warnings = read_fixture(workbook[FIXTURE_SHEET])
        tables = read_tables(workbook[STANDINGS_SHEET])
        errors, validation_warnings = validate_tournament(teams, matches, tables)

        payload = {
            "equipos": teams,
            "fixture": matches,
            "tablasPosiciones": tables,
            "institucional": {
                "quienesSomos": None,
                "whatsappUrl": None,
                "instagramUrl": None,
                "actualizacion": {
                    "ultimaSync": datetime.now(timezone.utc)
                    .isoformat(timespec="seconds")
                    .replace("+00:00", "Z")
                },
            },
        }
        return payload, errors, fixture_warnings + validation_warnings
    finally:
        workbook.close()


def write_json_atomic(output_path: Path, payload: dict[str, Any]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=output_path.parent,
            prefix=f".{output_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(payload, temporary_file, ensure_ascii=False, indent=2, allow_nan=False)
            temporary_file.write("\n")
        os.replace(temporary_path, output_path)
    except (OSError, TypeError, ValueError):
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass
        raise


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Valida el XLSX del torneo y genera data/torneo.json."
    )
    parser.add_argument(
        "xlsx",
        nargs="?",
        type=Path,
        help="archivo descargado .xlsx (por defecto, el único .xlsx de imports_local)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "torneo.json",
        help="ruta de salida (por defecto: data/torneo.json)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        input_path = args.xlsx if args.xlsx is not None else default_input_path()
        if input_path.suffix.lower() != ".xlsx":
            raise InputError("El archivo de entrada debe tener extensión .xlsx.")
        payload, errors, warnings = build_payload(input_path)
    except InputError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    for warning in warnings:
        print(f"ADVERTENCIA: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(
            f"Generación cancelada: {len(errors)} error(es); "
            f"no se modificó {args.output}.",
            file=sys.stderr,
        )
        return 1

    try:
        write_json_atomic(args.output, payload)
    except (OSError, TypeError, ValueError) as error:
        print(f"ERROR: no se pudo escribir {args.output}: {error}", file=sys.stderr)
        return 1

    print(
        f"OK: generado {args.output} con {len(payload['equipos'])} equipos, "
        f"{len(payload['fixture'])} partidos y {len(warnings)} advertencia(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())