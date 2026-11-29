import sys, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'verifications'))
import module_2, module_3, module_11

class ScanContracts(unittest.TestCase):
    def test_reference_and_alternative_spiral_formulas(self):
        expected=[c for d in range(60,10,-5) for c in [('move',d),('turn',90)]]
        reference=(ROOT/'solutions/module_2/for_loops_reference.py').read_text()
        self.assertTrue(module_11._student_route_matches(reference,expected))
        self.assertTrue(module_11._student_route_matches('for i in range(10):\n r.move_forward_distance(60-5*i)\n r.turn_right_angle(90)',expected))
        self.assertFalse(module_11._student_route_matches(reference.replace('range(0, 10)','range(0, 1)'),expected))

    def test_scan_reference_rejects_missing_reads_wrong_steps_and_forged_output(self):
        reference=(ROOT/'solutions/module_3/processing_sensor_data_reference.py').read_text()
        self.assertTrue(module_3._scan_program_matches(reference))
        for bad in [reference.replace('range(15)','range(1)'),reference.replace('dist = 1','dist = 5'),
                    reference.replace('octoliner.analog_read(4)','0'),reference.replace('sensor_3 > threshold','sensor_3 > threshold').replace('{sensor_3}','999').replace('{sensor_4}','999')]:
            self.assertFalse(module_3._scan_program_matches(bad))

    def test_spiral_requires_camera_route_even_with_correct_source(self):
        reference=(ROOT/'solutions/module_2/for_loops_reference.py').read_text()
        now=0
        points=[(50+i,30) for i in range(1,11)]
        # Widely spaced checkpoints prevent a stationary rover collecting them.
        points=[(50+i*10,30) for i in range(1,11)]
        position=(50,30);heading=0
        robot=SimpleNamespace(get_info=lambda:{'position':position},compute_angle_x=lambda:heading,draw_info=lambda image:image)
        with patch.object(module_2.time,'time',lambda:now),patch('camera_geometry.route_targets',return_value=points[::-1]):
            _,td,_,pending=module_2.for_loops(robot,None,None,reference)
            self.assertTrue(pending["success"])  # worker must keep observing
            now=59.5
            self.assertFalse(module_2.for_loops(robot,None,td,reference)[3]['success'])
            now=0
            _,td,_,_=module_2.for_loops(robot,None,None,reference)
            for p in points:
                now+=2;position=p;heading=(heading-90)%360
                _,td,_,_=module_2.for_loops(robot,None,td,reference)
            now=59.5
            self.assertTrue(module_2.for_loops(robot,None,td,reference)[3]['success'])

            # Correct source and all waypoints do not excuse a missing physical turn.
            now=0; position=(50,30); heading=0
            _,td,_,_=module_2.for_loops(robot,None,None,reference)
            for i,p in enumerate(points):
                now+=2;position=p
                if i<9: heading=(heading-90)%360
                _,td,_,_=module_2.for_loops(robot,None,td,reference)
            now=59.5
            self.assertFalse(module_2.for_loops(robot,None,td,reference)[3]['success'])
