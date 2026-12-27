"""Offline checks for the published AI HEAD R7 project. Native DRC runs separately."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import epru_reader
import route_score

CASE = ROOT / "cases/case2_buck_mcu_4layer"
EXPECTED = CASE / "expected/r7"
PROJECT = CASE / "input/AI_HEAD_R7.zip"
PCB = "AI_HEAD_R7/pcb/PCB1.epcb2"


class TestCase2R7(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(PROJECT) as archive:
            cls.entries = archive.namelist()
            cls.pcb = archive.read(PCB)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "PCB1.epcb2"
            path.write_bytes(cls.pcb)
            cls.board = epru_reader.parse_epru(path)

    def test_release_contents(self):
        self.assertCountEqual(self.entries, [
            "AI_HEAD_R7/AI_HEAD_R7.eprj3", PCB, "AI_HEAD_R7/panel/Panel1.epan2",
            "AI_HEAD_R7/sch/Schematic1/Schematic1.ecfg",
            "AI_HEAD_R7/sch/Schematic1/1_Power_USB_Pogo.esch2",
            "AI_HEAD_R7/sch/Schematic1/2_ESP32S3_LCD.esch2",
            "AI_HEAD_R7/sch/Schematic1/3_Camera_Audio.esch2",
        ])
        for line in (CASE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            digest, filename = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((CASE / filename).read_bytes()).hexdigest(),
                             digest, filename)
        drc = json.loads((EXPECTED / "drc.json").read_text(encoding="utf-8"))
        self.assertEqual(drc["input_zip_sha256"], hashlib.sha256(PROJECT.read_bytes()).hexdigest())
        self.assertTrue(drc["verified"] and drc["passed"])
        self.assertIsNone(drc["repourErr"])
        self.assertEqual(drc["repourOk"], self.board["summary"]["pour_count"])

    def test_archive_geometry(self):
        self.assertEqual(self.board["parse_stats"]["parse_errors"], 0)
        record = json.loads((EXPECTED / "measurements.json").read_text(encoding="utf-8"))
        self.assertEqual(record["pcb_sha256"], hashlib.sha256(self.pcb).hexdigest())
        for name in ("component_count", "defined_net_count", "line_count", "via_count"):
            self.assertEqual(self.board["summary"][name], record["summary"][name])
        self.assertEqual({line["layer_id"] for line in self.board["lines"]}, {1, 2})
        rules = route_score.load_rules_yaml(ROOT / "rules/lceda-rules.yaml")
        measured = route_score.evaluate_board(self.board, rules)
        expected = json.loads((EXPECTED / "audit.json").read_text(encoding="utf-8"))
        self.assertEqual({k: measured["metrics"][k] for k in expected["metrics"]}, expected["metrics"])
        self.assertEqual(measured["cost_score"], expected["cost_score"])

    def test_dock_and_mounting_points(self):
        pads = {p["pad_num"]: p for p in self.board["pads"] if p["designator"] == "J1"}
        self.assertEqual({n: p["net"] for n, p in pads.items()},
                         {"1": "POGO_RX", "2": "POGO_TX", "3": "GND", "4": "POGO_5V"})
        holes = {}
        on_board = False
        # Standalone mounting holes are stored as native PAD records in mil.
        for line in self.pcb.decode("utf-8-sig").splitlines():
            header, sep, body = line.partition("||")
            if not sep or not body.startswith("{"):
                continue
            kind = json.loads(header)["type"]
            item = json.loads(body.rstrip("|"))
            if kind == "DOCHEAD":
                on_board = item["docType"] == "PCB"
            elif kind == "PAD" and on_board and item.get("hole"):
                self.assertFalse(item["plated"])
                self.assertTrue(item["locked"])
                self.assertAlmostEqual(item["hole"]["width"] * .0254, 3.2, places=4)
                holes[item["num"]] = (item["centerX"] * .0254, item["centerY"] * .0254)
        self.assertEqual(set(holes), {"H1", "H2", "H3", "H4"})
        with (EXPECTED / "p4c-fit.csv").open(encoding="utf-8", newline="") as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(len(records), 8)
        ctrl = ROOT / "cases/case5_bal_car_ctrl_p4e"
        geometry = json.loads((ctrl / "expected/mechanical.json").read_text(encoding="utf-8"))
        self.assertEqual(geometry["NPTH_diameter"], 3.2)
        with (ctrl / "hardware/connectors.csv").open(encoding="utf-8-sig", newline="") as stream:
            dock = {p["Pin"]: p["PCB_net"] for p in csv.DictReader(stream)
                    if p["Connector"] == "J3"}
        self.assertEqual(len({row["AI_R7"] for row in records}), 8)
        for row in records:
            ref = row["AI_R7"]
            if ref in holes:
                x, y = holes[ref]
                matched = geometry["NPTH_centres"][ref]
            else:
                socket, net = row["P4C"].split()
                pin = socket.split(".")[1]
                matched = geometry["J3_top_view_pads"][pin]
                self.assertEqual(dock[pin], net)
                pad = pads[str(5 - int(pin))]
                self.assertEqual(ref, "J1." + pad["pad_num"] + " " + pad["net"])
                x, y = pad["x_mm"], pad["y_mm"]
            self.assertEqual(matched, [float(row["P4C_x_mm"]), float(row["P4C_y_mm"])])
            self.assertAlmostEqual(31 + x, float(row["P4C_x_mm"]), places=4)
            self.assertAlmostEqual(19.9 - y, float(row["P4C_y_mm"]), places=4)
