"""焊盘出线、未拆分干线和临时窗口的回归用例。测试不连接编辑器。"""
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cli_bridge
import route_score


def track(a, b, layer=1, net="N"):
    angle = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    return dict(id=str((a, b)), start_mm=a, end_mm=b, angle_deg=angle,
                length_mm=math.dist(a, b), width_mm=.2, net=net, layer_id=layer)


def score(*lines, **pad):
    p = dict(x_mm=0., y_mm=0., angle_deg=0., width_mm=2., height_mm=.6,
             layer_id=1, net="N", pad_type="SMD", pad_shape="RECT",
             designator="U1", pad_num="1")
    p.update(pad)
    return route_score.evaluate_board(dict(lines=lines, pads=[p]), {})


class TestFanout(unittest.TestCase):
    def test_end_and_long_side(self):
        self.assertEqual(score(track((0,0),(2,0)))["metrics"]["pad_exit_review_count"], 0)
        a = score(track((0,2),(0,0)))
        self.assertEqual(a["metrics"]["t_junction_node_count"], 0)
        item = a["fanout_review"]["pad_exits"][0]
        self.assertEqual((item["reason"],item["designator"],item["pad_num"]), ("side","U1","1"))

    def test_rotated_and_square(self):
        self.assertEqual(score(track((0,0),(0,-2)), angle_deg=90, pad_shape="OVAL")["metrics"]["pad_exit_review_count"], 0)
        self.assertEqual(score(track((0,0),(0,2)), width_mm=.6)["metrics"]["pad_exit_review_count"], 0)
        self.assertEqual(score(track((0,0),(2,0)), angle_deg=90)["metrics"]["pad_exit_review_count"], 1)

    def test_bad_escape(self):
        for bad, reason in [(track((0,0),(2,2)), "diagonal"),(track((0,.2),(2,.2)), "offset")]:
            self.assertEqual(score(bad)["fanout_review"]["pad_exits"][0]["reason"],reason)
        bad = score(track((0,0),(1.05,0)),track((1.05,0),(1.5,.45)))
        self.assertEqual(bad["fanout_review"]["pad_exits"][0]["reason"],"early_turn")
        ok = score(track((0,0),(1.05,0)),track((1.05,0),(1.5,0)))
        self.assertEqual(ok["metrics"]["pad_exit_review_count"],0)

    def test_skip_unsupported(self):
        for bad in [track((0,0),(0,2),2), track((0,0),(0,2),net="M"),track((0,0),(0,.1))]:
            self.assertEqual(score(bad)["metrics"]["pad_exit_review_count"],0)
        self.assertEqual(score(track((0,0),(0,2)),pad_type="THT")["fanout_review"]["pads_examined"],0)

    def test_unsplit_tee(self):
        main=track((0,3),(4,3))
        br=track((2,3),(2,4))
        a=score(main,br)
        self.assertEqual(a["metrics"]["t_junction_node_count"],0)
        self.assertEqual(a["metrics"]["unsplit_t_review_count"],1)
        self.assertEqual(a["fanout_review"]["unsplit_t"][0]["xy_mm"],[2,3])
        for other in [track((2,3),(2,4),2), track((2,3),(2,4),net="Q"),
                      track((1,3),(2,3)),track((4,3),(4,4)),track((2,3.1),(2,4))]:
            self.assertEqual(score(main,other)["metrics"]["unsplit_t_review_count"],0)
        split=score(track((0,3),(2,3)),track((2,3),(4,3)),br)
        self.assertEqual(split["metrics"]["unsplit_t_review_count"],0)
        self.assertEqual(split["metrics"]["t_junction_node_count"],1)


class TestCleanup(unittest.TestCase):
    def setUp(self):
        self.cli=Path("fake")
        self.project=Path("dummy.eprj3")
        self.opened={"ok":True,"json":{"value":{"sessionId":"own"}}}

    def test_visible_temporary_closed_on_early_error(self):
        with patch.object(cli_bridge,"open_project",return_value=self.opened), \
             patch.object(cli_bridge,"build_repour_and_drc_js",side_effect=ValueError("example")), \
             patch.object(cli_bridge,"close_session") as close:
            with self.assertRaises(ValueError):
                cli_bridge.run_drc_and_repour(self.cli,self.project,headless=False)
            close.assert_called_once_with(self.cli,"own",destroy=True)

    def test_failed_close_reported(self):
        with patch.object(cli_bridge,"open_project",return_value=self.opened), \
             patch.object(cli_bridge,"invoke_js",return_value={"ok":True}), \
             patch.object(cli_bridge,"close_session",return_value={"ok":False}):
            result=cli_bridge.run_drc_and_repour(self.cli,self.project)
            self.assertFalse(result["ok"])
            self.assertEqual(result["stage"],"cleanup")

    def test_no_session_no_close(self):
        with patch.object(cli_bridge,"open_project",return_value={"ok":True,"json":{"value":{"sessionId":None}}}), \
             patch.object(cli_bridge,"close_session") as close, patch.object(cli_bridge,"invoke_js") as invoke:
            self.assertFalse(cli_bridge.run_drc_and_repour(self.cli,self.project)["ok"])
            close.assert_not_called()
            invoke.assert_not_called()
