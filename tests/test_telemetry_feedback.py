"""Simulate worker frames without OpenCV or a physical robot."""
import ast
import math
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
CODE = (ROOT / 'solutions/module_4/telemetry_reference.py').read_text()
REPORT = 'STATUS:name=Test;dist=40;time=4;speed=10;ready=True'


class TelemetryFeedback(unittest.TestCase):
    def replay(self, report=REPORT, code=CODE, position=(115, 30)):
        source = ROOT / 'verifications/module_4.py'
        fn = next(n for n in ast.parse(source.read_text()).body
                  if isinstance(n, ast.FunctionDef) and n.name == 'telemetry')
        clock = SimpleNamespace(now=0)
        ns = dict(ast=ast, math=math, time=SimpleNamespace(time=lambda: clock.now))
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), 'exec'), ns)
        robot = SimpleNamespace(position=(75, 30), get_msg=lambda: None, draw_info=lambda f: f)
        verify = ns['telemetry']
        _, state, _, _ = verify(robot, None, None, code)
        clock.now = 4
        robot.position = position
        robot.get_msg = lambda: report
        _, state, _, result = verify(robot, None, state, code)
        if not state['data']['completed_verdict']:
            clock.now = 21
            _, state, _, result = verify(robot, None, state, code)
        return clock.now, result['success']

    def test_completes_on_report(self):
        self.assertEqual(self.replay(), (4, True))

    def test_invalid_reports(self):
        for value in ('0', 'NaN', 'inf', '-10', 'wrong', '22'):
            with self.subTest(speed=value):
                self.assertEqual(self.replay(REPORT.replace('speed=10', 'speed='+value)), (21, False))

    def test_requires_movement_and_code(self):
        self.assertFalse(self.replay(position=(75, 30))[1])
        self.assertFalse(self.replay(code='print("fake")\n# '+CODE.replace('\n', '\n# '))[1])
