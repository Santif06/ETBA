import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

from scripts.build_torneo import main


TABLE_HEADERS = [
    "POS.",
    "EQUIPO",
    "PG",
    "PE",
    "PP",
    "GF",
    "GC",
    "DG",
    "PUNTOS",
    "CLASIF.",
]


def create_workbook(path: Path, first_home_score: object = 1) -> None:
    workbook = Workbook()
    teams = workbook.active
    teams.title = "EQUIPOS"
    fixture = workbook.create_sheet("FIXTURE")
    tables = workbook.create_sheet("TABLAS DE POSICIONES")

    for row_number in range(7, 21):
        index = row_number - 6
        teams.cell(row_number, 1, f"E{index:02}")
        teams.cell(row_number, 2, f"Equipo {index:02}")
        teams.cell(row_number, 3, "A" if index <= 7 else "B")
        teams.cell(row_number, 4, 5)
        teams.cell(row_number, 5, "OK")

    fixture.cell(5, 1, "FECHA 01")
    first_header = [
        "ID PARTIDO",
        "FECHA",
        "ZONA",
        "LOCAL",
        "GL",
        "GV",
        "VISITANTE",
        "ESTADO",
        "MVP",
    ]
    for column, value in enumerate(first_header, start=1):
        fixture.cell(6, column, value)
    first_match = [
        "F01-P01",
        1,
        "A",
        "Equipo 01",
        first_home_score,
        0,
        "Equipo 02",
        "FINALIZADO",
        None,
    ]
    for column, value in enumerate(first_match, start=1):
        fixture.cell(7, column, value)

    fixture.cell(16, 1, "FECHA 02")
    second_header = first_header.copy()
    second_header[2] = "SECTOR"
    for column, value in enumerate(second_header, start=1):
        fixture.cell(17, column, value)
    second_match = [
        "F02-P01",
        2,
        "INTERZONAL",
        "Equipo 03",
        None,
        None,
        "Equipo 04",
        "PENDIENTE",
        None,
    ]
    for column, value in enumerate(second_match, start=1):
        fixture.cell(18, column, value)

    for row_number in (6, 17, 28):
        for column, value in enumerate(TABLE_HEADERS, start=1):
            tables.cell(row_number, column, value)
    workbook.save(path)
    workbook.close()


class BuildTorneoTests(unittest.TestCase):
    def test_reads_multiple_fixture_headers_and_normalizes_sector(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            source = temporary_path / "torneo.xlsx"
            output = temporary_path / "torneo.json"
            create_workbook(source)

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
                io.StringIO()
            ):
                exit_code = main([str(source), "--output", str(output)])

            self.assertEqual(exit_code, 0)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["equipos"]), 14)
            self.assertEqual(len(payload["fixture"]), 2)
            self.assertEqual(
                [match["zona"] for match in payload["fixture"]],
                ["A", "INTERZONAL"],
            )

    def test_blocking_validation_does_not_replace_existing_json(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            source = temporary_path / "torneo.xlsx"
            output = temporary_path / "torneo.json"
            create_workbook(source, first_home_score="no numérico")
            output.write_text("contenido anterior\n", encoding="utf-8")
            errors = io.StringIO()

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
                errors
            ):
                exit_code = main([str(source), "--output", str(output)])

            self.assertEqual(exit_code, 1)
            self.assertIn("FINALIZADO requiere GL y GV", errors.getvalue())
            self.assertEqual(
                output.read_text(encoding="utf-8"),
                "contenido anterior\n",
            )


if __name__ == "__main__":
    unittest.main()
