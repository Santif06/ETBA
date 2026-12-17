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
    teams.title = "BRIAN - EQUIPOS"
    fixture = workbook.create_sheet("BRIAN - FIXTURE")
    tables = workbook.create_sheet("BRIAN - TABLAS DE POSICIONES")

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
        "Fabrizio Morales | Equipo 01 |  | J0001",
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

    fixture.cell(27, 1, "FECHA 03")
    third_header = first_header.copy()
    third_header[2] = "SECTOR"
    for column, value in enumerate(third_header, start=1):
        fixture.cell(28, column, value)
    third_match = [
        "F03-P01",
        3,
        "ZONA B",
        "Equipo 05",
        None,
        None,
        "Equipo 06",
        "PENDIENTE",
        None,
    ]
    for column, value in enumerate(third_match, start=1):
        fixture.cell(29, column, value)

    for row_number in (6, 17, 28):
        for column, value in enumerate(TABLE_HEADERS, start=1):
            tables.cell(row_number, column, value)
    for row_number, values in enumerate(
        (
            [2, "Equipo 02", 4, 1, 0, 8, 3, 5, 13, "CLASIFICADO"],
            [1, "Equipo 01", 5, 0, 0, 11, 2, 9, 15, "CLASIFICADO"],
        ),
        start=7,
    ):
        for column, value in enumerate(values, start=1):
            tables.cell(row_number, column, value)
    for row_number, values in (
        (18, [3, "Equipo 08", 2, 3, 1, 7, 5, 2, 9, "CLASIFICADO"]),
        (29, [4, "Equipo 04", 6, 2, 1, 12, 8, 4, 20, "ELIMINADO"]),
    ):
        for column, value in enumerate(values, start=1):
            tables.cell(row_number, column, value)
    workbook.save(path)
    workbook.close()


class BuildTorneoTests(unittest.TestCase):
    def test_reads_fixture_headers_cleans_mvp_and_preserves_standings(self) -> None:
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
            self.assertEqual(len(payload["fixture"]), 3)
            self.assertEqual(
                [match["zona"] for match in payload["fixture"]],
                ["A", "INTERZONAL", "B"],
            )
            self.assertEqual(
                [match["mvp"] for match in payload["fixture"]],
                ["Fabrizio Morales", None, None],
            )
            self.assertEqual(
                payload["tablasPosiciones"]["zonaA"],
                [
                    {
                        "pos": 2,
                        "equipo": "Equipo 02",
                        "pg": 4,
                        "pe": 1,
                        "pp": 0,
                        "gf": 8,
                        "gc": 3,
                        "dg": 5,
                        "puntos": 13,
                        "clasif": "CLASIFICADO",
                        "igualdad": None,
                    },
                    {
                        "pos": 1,
                        "equipo": "Equipo 01",
                        "pg": 5,
                        "pe": 0,
                        "pp": 0,
                        "gf": 11,
                        "gc": 2,
                        "dg": 9,
                        "puntos": 15,
                        "clasif": "CLASIFICADO",
                        "igualdad": None,
                    },
                ],
            )
            for section, expected_entry in (
                (
                    "zonaB",
                    {
                        "pos": 3,
                        "equipo": "Equipo 08",
                        "pg": 2,
                        "pe": 3,
                        "pp": 1,
                        "gf": 7,
                        "gc": 5,
                        "dg": 2,
                        "puntos": 9,
                        "clasif": "CLASIFICADO",
                        "igualdad": None,
                    },
                ),
                (
                    "general",
                    {
                        "pos": 4,
                        "equipo": "Equipo 04",
                        "pg": 6,
                        "pe": 2,
                        "pp": 1,
                        "gf": 12,
                        "gc": 8,
                        "dg": 4,
                        "puntos": 20,
                        "clasif": "ELIMINADO",
                        "igualdad": None,
                    },
                ),
            ):
                self.assertEqual(
                    payload["tablasPosiciones"][section],
                    [expected_entry],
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
