import cv2
import math
import time
import os
import numpy as np
import re

target_points = {
    'concept_of_error': [(104, 76),(0,-30)],           # Start: x=104, y=76, direction=-30
    'upgraded_relay_controller': [(40, 30), (30, 0)],   # Start: x=40, y=30
    'proportional_control': [(40, 30),(30, 0)],        # Start: x=40, y=30
    'adaptive_speed': [(40, 30),(30, 0)],              # Start: x=40, y=30
}

block_library_functions = {
    'concept_of_error': False,
    'upgraded_relay_controller': False,
    'proportional_control': False,
    'adaptive_speed': False,
}


def get_block_library_functions(task):
    """Retrieve block library status for a given task."""
    return block_library_functions.get(task, False)


def get_target_points(task):
    """Retrieve target points for a given task."""
    return target_points.get(task, [])



# ============================================================================
# Task 5.1: Concept of Error
# ============================================================================
def concept_of_error(robot, image, td, user_code=None):
    """
    Verification for lesson: Concept of Error — 5.1
    Start: x=104, y=76, direction=-30
    """

    if td is not None and td["data"].get("final_result") is not None:
        return image, td, td["data"]["final_text"], td["data"]["final_result"].copy()

    # ===== CONFIGURATION =====
    #TASK_DURATION = 30
    
    # Movement tracking
    MIN_FORWARD_DISTANCE = 25.0  # cm (target is 30cm, allow some tolerance)
    MAX_FORWARD_DISTANCE = 35.0  # cm
    
    # MQTT message tracking
    MIN_ERROR_MESSAGES = 8  # Each sweep prints 5 messages, expect at least 8 total
    # =========================

    # ── default result and text ───────────────────────────────────────────────
    result = {
        "success": True,
        "description": "You are amazing! The Robot has completed the assignment",
        "score": 100
    }
    text = "Waiting for messages..."

    image = robot.draw_info(image)

    # ── first-frame initialisation ────────────────────────────────────────────
    if td is None:
        # ── code validation ───────────────────────────────────────────────────
        lines        = user_code.split('\n') if user_code else []
        active_lines = [line.split('#')[0] for line in lines]
        active_code  = '\n'.join(active_lines)

        has_track_line      = 'octoliner.track_line()' in active_code
        has_error_print     = 'print' in active_code and 'Error' in active_code
        sweep_count         = active_code.count('diagnostic_sweep(')
        has_two_sweeps      = sweep_count >= 2
        has_forward_move    = 'move_forward_distance(30)' in active_code
        
        code_valid = (
            has_track_line and has_error_print and has_two_sweeps and has_forward_move
        )

        missing = []
        if not has_track_line:   missing.append('octoliner.track_line()')
        if not has_error_print:  missing.append('print("Error:", ...)')
        if not has_two_sweeps:   missing.append('two diagnostic_sweep() calls')
        if not has_forward_move: missing.append('move_forward_distance(30)')

        # ── td state init ─────────────────────────────────────────────────────
        td = {
            "start_time": time.time(),
            "end_time":   time.time() + 10,
            "data": {
                "code_valid":            code_valid,
                "missing":               missing,
                "completed_verdict":     False,
                
                # Position tracking
                "start_position":        None,
                "max_distance_moved":    0.0,
                
                # MQTT message tracking
                "error_messages":        [],
                "error_values":          [],
                "left_sweep_values":     [],
                "right_sweep_values":    [],
                "left_sweep_detected":   False,
                "right_sweep_detected":  False,
                "last_message":          None,
                "sweep_phase":           "first",  # "first", "forward", "second"
            }
        }

    # ── code invalid notice ───────────────────────────────────────────────────
    if not td["data"]["code_valid"]:
        text = f"Code missing: {', '.join(td['data']['missing'])}"

    # ── position tracking ─────────────────────────────────────────────────────
    pos = robot.position
    if pos is not None:
        if td["data"]["start_position"] is None:
            td["data"]["start_position"] = pos
        else:
            dx = pos[0] - td["data"]["start_position"][0]
            dy = pos[1] - td["data"]["start_position"][1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > td["data"]["max_distance_moved"]:
                td["data"]["max_distance_moved"] = dist

    # ── MQTT message parsing ──────────────────────────────────────────────────
    msg = robot.get_msg()
    if msg is not None:
        td["data"]["last_message"] = msg
        
        # Look for "Error: <value>" pattern
        match = re.search(r'Error:\s*([-+]?[0-9]*\.?[0-9]+)', msg)
        if match:
            error_value = float(match.group(1))
            td["data"]["error_messages"].append(msg)
            td["data"]["error_values"].append(error_value)
            
            # Separate errors by sweep phase (no value checking, just collect)
            if td["data"]["sweep_phase"] == "first":
                td["data"]["left_sweep_values"].append(error_value)
                    
            elif td["data"]["sweep_phase"] == "second":
                td["data"]["right_sweep_values"].append(error_value)
        
        # Detect phase transitions and sweep completion from MQTT messages
        if "Starting sweep" in msg:
            if td["data"]["sweep_phase"] == "first":
                td["data"]["left_sweep_detected"] = True
            elif td["data"]["sweep_phase"] == "forward":
                td["data"]["sweep_phase"] = "second"
                td["data"]["right_sweep_detected"] = True
                
        if "Sweep complete" in msg and td["data"]["sweep_phase"] == "first":
            td["data"]["sweep_phase"] = "forward"

    # ── live status text ──────────────────────────────────────────────────────
    if not td["data"].get("completed_verdict"):
        if td["data"]["last_message"] is not None:
            text = f"Last message: {td['data']['last_message']}"
        
        error_count = len(td["data"]["error_messages"])
        distance = td["data"]["max_distance_moved"]
        if error_count > 0 or distance > 0:
            text = f"Last message: {td['data']['last_message']} | Position errors: {error_count}, Distance: {distance:.1f}cm"

    # ── timeout / final verdict (fires exactly once) ──────────────────────────
    if td["end_time"] - time.time() < 1 and not td["data"].get("completed_verdict"):
        td["data"]["completed_verdict"] = True
        
        if not td["data"]["code_valid"]:
            result["success"]     = False
            result["score"]       = 0
            result["description"] = f"Code missing: {', '.join(td['data']['missing'])} | Score: 0"
            text = "Code validation failed."
        
        else:
            # Evaluate mission performance
            error_count = len(td["data"]["error_messages"])
            distance_moved = td["data"]["max_distance_moved"]
            left_values = td["data"]["left_sweep_values"]
            right_values = td["data"]["right_sweep_values"]
            
            # Format sweep gradients for display
            left_gradient = ", ".join([f"{v:.2f}" for v in left_values]) if left_values else "none"
            right_gradient = ", ".join([f"{v:.2f}" for v in right_values]) if right_values else "none"
            
            # Success criteria
            has_enough_messages = error_count >= MIN_ERROR_MESSAGES
            moved_correct_distance = MIN_FORWARD_DISTANCE <= distance_moved <= MAX_FORWARD_DISTANCE
            detected_sweeps = td["data"]["left_sweep_detected"] and td["data"]["right_sweep_detected"]
            robot_moved = distance_moved > 5.0  # Robot moved at all
            
            if has_enough_messages and moved_correct_distance and detected_sweeps:
                result["success"]     = True
                result["score"]       = 100
                result["description"] = f"Perfect! Left sweep: [{left_gradient}], Right sweep: [{right_gradient}] | Distance: {distance_moved:.1f}cm | Score: 100"
                text = f"Mission complete! Left: [{left_gradient}], Right: [{right_gradient}]"
            
            elif has_enough_messages and detected_sweeps:
                # Got the error messages but movement was off
                result["success"]     = False
                result["score"]       = 70
                result["description"] = f"Error gradient correct. Left: [{left_gradient}], Right: [{right_gradient}] | Distance: {distance_moved:.1f}cm (expected ~30cm) | Score: 70"
                text = f"Error tracking successful. Left: [{left_gradient}], Right: [{right_gradient}]"
            
            elif has_enough_messages:
                # Got messages but didn't detect proper sweep gradient
                result["success"]     = False
                result["score"]       = 50
                result["description"] = f"Received {error_count} messages. Left: [{left_gradient}], Right: [{right_gradient}] | Sweeps unclear | Score: 50"
                text = f"Error messages received. Left: [{left_gradient}], Right: [{right_gradient}]"
            
            elif robot_moved:
                # Robot moved but no error messages
                result["success"]     = False
                result["score"]       = 30
                result["description"] = f"Robot moved {distance_moved:.1f}cm but no error messages detected | Score: 30"
                text = "Robot moved but error printing not working."
            
            else:
                # Nothing happened
                result["success"]     = False
                result["score"]       = 0
                result["description"] = f"Task incomplete. Messages: {error_count}, Distance: {distance_moved:.1f}cm | Score: 0"
                text = "Task incomplete. Check code execution."

    if td["data"].get("completed_verdict"):
        td["data"]["final_result"] = result.copy()
        td["data"]["final_text"] = text
    return image, td, text, result


# ============================================================================
# Task 5.2: Upgraded Relay Controller
# ============================================================================
def _track_route(data, position):
    """Approximate travel in camera coordinates. Keep radial progress for grading."""
    if position is None or not all(math.isfinite(v) for v in position):
        return None
    now = time.time()
    anchor = data.get("path_anchor")
    if anchor is None:
        data.update(start_position=position, path_anchor=position, path_time=now, path_cm=0.0)
        return position

    step = math.dist(position, anchor)
    # Ignore sub-centimetre tag jitter and isolated jumps between adjacent frames.
    elapsed = max(0, now - data["path_time"])
    if step > 3 + 65 * elapsed:
        return None
    if step >= 0.8:
        data.update(path_anchor=position, path_time=now, path_cm=data["path_cm"] + step)
    radius = math.dist(position, data["start_position"])
    data["max_distance_moved"] = max(data["max_distance_moved"], radius)
    return position


def upgraded_relay_controller(robot, image, td, user_code=None):
    """
    Verification for lesson: Upgraded Relay Controller — 5.2
    Start: x=40, y=30
    Checkpoints: (105, 60), (60, 90), (80, 30) - required in order
    """

    # Preserve the verdict on subsequent frames until the worker ends the run.
    if td is not None and td["data"].get("final_result") is not None:
        return image, td, td["data"]["final_text"], td["data"]["final_result"].copy()

    # ===== CONFIGURATION =====
    TASK_DURATION = 90
    
    # Movement tracking
    MIN_MOVEMENT_DISTANCE = 30.0  # cm - should move at least this far
    
    # Checkpoints required in order
    CHECKPOINT_RADIUS = 10.0  # cm
    CHECKPOINTS = [(105, 60), (60, 90), (80, 30)]  # Full lap challenge
    # =========================

    # ── default result and text ───────────────────────────────────────────────
    result = {
        "success": True,
        "description": "You are amazing! The Robot has completed the assignment",
        "score": 100
    }
    text = "Waiting for messages..."

    image = robot.draw_info(image)

    # ── first-frame initialisation ────────────────────────────────────────────
    if td is None:
        # ── code validation ───────────────────────────────────────────────────
        lines        = user_code.split('\n') if user_code else []
        active_lines = [line.split('#')[0] for line in lines]
        active_code  = '\n'.join(active_lines)

        has_while_true      = 'while True' in active_code
        has_analog_read     = 'analog_read_all()' in active_code
        has_track_line      = 'track_line()' in active_code
        has_max_check       = has_line_loss_failsafe(active_code)
        has_robot_stop      = 'robot.stop()' in active_code
        has_break           = 'break' in active_code
        has_left_threshold  = '< -0.3' in active_code or '<-0.3' in active_code
        has_right_threshold = '> 0.3' in active_code or '>0.3' in active_code
        
        code_valid = (
            has_while_true and has_analog_read and has_track_line
            and has_max_check and has_robot_stop and has_break
            and has_left_threshold and has_right_threshold
        )

        missing = []
        if not has_while_true:      missing.append('while True loop')
        if not has_analog_read:     missing.append('analog_read_all()')
        if not has_track_line:      missing.append('track_line()')
        if not has_max_check:       missing.append('max(sensor_array) < 700 failsafe')
        if not has_robot_stop:      missing.append('robot.stop()')
        if not has_break:           missing.append('break statement')
        if not has_left_threshold:  missing.append('left threshold (< -0.3)')
        if not has_right_threshold: missing.append('right threshold (> 0.3)')

        # ── td state init ─────────────────────────────────────────────────────
        # The worker compares end_time after frame transport. Leave time to
        # return the actual verdict before it can accept a pending frame.
        start = time.time()
        td = {
            "start_time": start,
            "deadline": start + TASK_DURATION,
            "end_time": start + TASK_DURATION + 2,
            "data": {
                "code_valid":            code_valid,
                "missing":               missing,
                "completed_verdict":     False,
                
                # Position tracking
                "start_position":        None,
                "max_distance_moved":    0.0,
                
                # MQTT message tracking
                "last_message":          None,
                "critical_message_seen": False,
                
                # Checkpoint tracking (visual only)
                "checkpoints_hit":       [],
                "checkpoints_remaining": list(CHECKPOINTS),
                
                # Flag image assets
                "flag":                  None,
                "flag_mask":             None,
                "flag_green":            None,
                "flag_green_mask":       None,
                "image_error":           False,
            }
        }

        # ── flag image loading (dual-path fallback) ───────────────────────────
        try:
            basepath = os.path.abspath(os.path.dirname(__file__))
            filepath = os.path.join(basepath, "auto_tests", "images", "flag_finish.jpg")
            if not os.path.exists(filepath):
                filepath = os.path.join(basepath, "images", "flag_finish.jpg")
            flag = cv2.imread(filepath)
            if flag is None:
                raise FileNotFoundError(f"flag_finish.jpg not found at {filepath}")
            flag = cv2.resize(flag, (int(flag.shape[1] / 3), int(flag.shape[0] / 3)))
            mask = cv2.bitwise_not(cv2.inRange(flag,
                                               np.array([0, 240, 0]),
                                               np.array([50, 255, 50])))
            td["data"]["flag"]      = flag
            td["data"]["flag_mask"] = mask
            flag_green = flag.copy()
            flag_green[mask > 0] = (0, 200, 0)
            td["data"]["flag_green"]      = flag_green
            td["data"]["flag_green_mask"] = mask
        except Exception as e:
            print(f"Flag load error: {e} — falling back to circle markers")
            td["data"]["image_error"] = True

    # ── code invalid notice ───────────────────────────────────────────────────
    if not td["data"]["code_valid"]:
        text = f"Code missing: {', '.join(td['data']['missing'])}"

    # ── position tracking ─────────────────────────────────────────────────────
    expired = time.time() >= td["deadline"]
    pos = None if expired else _track_route(td["data"], robot.position)

    # ── checkpoint detection (required in order) ───────────────────────────
    if pos is not None and td["data"]["checkpoints_remaining"]:
        next_cp = td["data"]["checkpoints_remaining"][0]
        dist = math.sqrt((pos[0] - next_cp[0])**2 + (pos[1] - next_cp[1])**2)
        if dist < CHECKPOINT_RADIUS:
            td["data"]["checkpoints_hit"].append(next_cp)
            td["data"]["checkpoints_remaining"].pop(0)

    # ── MQTT message parsing ──────────────────────────────────────────────────
    msg = robot.get_msg()
    if msg is not None:
        td["data"]["last_message"] = msg
        
        # Detect failsafe trigger
        if "CRITICAL" in msg or "Line lost" in msg or "Emergency Stop" in msg:
            td["data"]["critical_message_seen"] = True

    # ── live status text ──────────────────────────────────────────────────────
    if not td["data"].get("completed_verdict"):
        if td["data"]["last_message"] is not None:
            text = f"Last message: {td['data']['last_message']}"
        
        distance = td["data"].get("path_cm", 0.0)
        checkpoints_hit = len(td["data"]["checkpoints_hit"])
        total_checkpoints = len(CHECKPOINTS)
        
        if distance > 0:
            text = f"Last message: {td['data']['last_message']} | Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints}"

    # ── overlay drawing (checkpoints with flags) ──────────────────────────────
    pos_px = robot.position_px
    if pos is not None and pos_px is not None and pos[0] != 0:
        px_per_cm  = pos_px[0] / pos[0]
        radius_px  = int(CHECKPOINT_RADIUS * px_per_cm)
        flag       = td["data"]["flag"]
        flag_mask  = td["data"]["flag_mask"]
        flag_green = td["data"]["flag_green"]
        use_flag   = not td["data"]["image_error"] and flag is not None
        hits       = td["data"]["checkpoints_hit"]

        for cp_cm in CHECKPOINTS:
            cp_px = (int(cp_cm[0] * px_per_cm), int(cp_cm[1] * px_per_cm))
            hit   = cp_cm in hits
            cv2.circle(image, cp_px, radius_px, (0, 200, 0) if hit else (0, 200, 255), 1)
            
            if use_flag:
                draw_flag = flag_green if hit else flag
                half_w = draw_flag.shape[1] // 2
                half_h = draw_flag.shape[0] // 2
                r0 = cp_px[1] - half_h
                r1 = cp_px[1] + (draw_flag.shape[0] - half_h)
                c0 = cp_px[0] - half_w
                c1 = cp_px[0] + (draw_flag.shape[1] - half_w)
                if 0 <= r0 and r1 < image.shape[0] and 0 <= c0 and c1 < image.shape[1]:
                    cv2.copyTo(draw_flag, flag_mask, image[r0:r1, c0:c1])
            else:
                cv2.circle(image, cp_px, 5, (0, 200, 0) if hit else (0, 200, 255), -1)

    # ── timeout / final verdict (fires exactly once) ──────────────────────────
    if expired or not td["data"]["checkpoints_remaining"]:
        td["end_time"] = time.time()
        td["data"]["completed_verdict"] = True
        
        if not td["data"]["code_valid"]:
            result["success"]     = False
            result["score"]       = 0
            result["description"] = f"Code missing: {', '.join(td['data']['missing'])} | Score: 0"
            text = "Code validation failed."
        
        else:
            # Evaluate mission performance
            distance_moved = td["data"]["max_distance_moved"]
            robot_moved = distance_moved >= MIN_MOVEMENT_DISTANCE
            checkpoints_hit = len(td["data"]["checkpoints_hit"])
            total_checkpoints = len(CHECKPOINTS)
            
            # Success criteria
            if robot_moved and checkpoints_hit == total_checkpoints:
                result["success"]     = True
                result["score"]       = 100
                result["description"] = f"Perfect! Relay controller working. Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints} | Score: 100"
                text = f"All checkpoints reached. Stopping automatically. Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints}"
            
            elif robot_moved:
                result.update(success=False, score=int(100 * checkpoints_hit / total_checkpoints),
                              description=f"Route incomplete: Checkpoints: {checkpoints_hit}/{total_checkpoints}, Path: {distance:.1f}cm")
                text = result["description"]

            elif distance_moved >= 10.0:
                # Robot moved some but not enough
                result["success"]     = False
                result["score"]       = 60
                result["description"] = f"Robot moved {distance_moved:.1f}cm (expected ≥{MIN_MOVEMENT_DISTANCE}cm), Checkpoints: {checkpoints_hit}/{total_checkpoints} | Score: 60"
                text = f"Relay controller works but robot stopped early. Checkpoints: {checkpoints_hit}/{total_checkpoints}"
            
            else:
                # Robot barely moved
                result["success"]     = False
                result["score"]       = 0
                result["description"] = f"Robot barely moved ({distance_moved:.1f}cm) | Score: 0"
                text = "Task incomplete. Check code execution."

    if td["data"].get("completed_verdict"):
        td["data"]["final_result"] = result.copy()
        td["data"]["final_text"] = text
    return image, td, text, result


# ============================================================================
# Task 5.3: Proportional Control
# ============================================================================
def proportional_control(robot, image, td, user_code=None):
    """
    Verification for lesson: Proportional Control — 5.3
    Start: x=40, y=30
    Checkpoints: (105, 60), (60, 90), (80, 30) - required in order
    """

    # Preserve the final verdict until the worker finishes the run.
    if td is not None and td["data"].get("final_result") is not None:
        return image, td, td["data"]["final_text"], td["data"]["final_result"].copy()

    # ===== CONFIGURATION =====
    TASK_DURATION = 90
    
    # Movement tracking
    MIN_MOVEMENT_DISTANCE = 10.0  # cm - anti-cheat minimum
    
    # Checkpoints required in order, matching the simulator
    CHECKPOINT_RADIUS = 10.0  # cm
    CHECKPOINTS = [(105, 60), (60, 90), (80, 30)]  # Full lap challenge
    # =========================

    # ── default result and text ───────────────────────────────────────────────
    result = {
        "success": True,
        "description": "You are amazing! The Robot has completed the assignment",
        "score": 100
    }
    text = "Waiting for messages..."

    image = robot.draw_info(image)

    # ── first-frame initialisation ────────────────────────────────────────────
    if td is None:
        # ── code validation ───────────────────────────────────────────────────
        lines        = user_code.split('\n') if user_code else []
        active_lines = [line.split('#')[0] for line in lines]
        active_code  = '\n'.join(active_lines)

        has_while_true      = 'while True' in active_code
        has_analog_read     = 'analog_read_all()' in active_code
        has_track_line      = 'track_line()' in active_code
        has_max_check       = has_line_loss_failsafe(active_code)
        has_robot_stop      = 'robot.stop()' in active_code
        has_break           = 'break' in active_code
        
        # P-controller checks
        has_base_speed = 'base_speed' in active_code
        has_kp         = 'kp' in active_code or 'Kp' in active_code or 'KP' in active_code
        has_p_calc     = '* position' in active_code  # P = kp * position
        has_left_speed = 'left_speed' in active_code
        has_right_speed = 'right_speed' in active_code
        has_add_subtract = ('+' in active_code and '-' in active_code)
        
        code_valid = (
            has_while_true and has_analog_read and has_track_line
            and has_max_check and has_robot_stop and has_break
            and has_base_speed and has_kp and has_p_calc
            and has_left_speed and has_right_speed and has_add_subtract
        )

        missing = []
        if not has_while_true:      missing.append('while True loop')
        if not has_analog_read:     missing.append('analog_read_all()')
        if not has_track_line:      missing.append('track_line()')
        if not has_max_check:       missing.append('max(sensor_array) < 700 failsafe')
        if not has_robot_stop:      missing.append('robot.stop()')
        if not has_break:           missing.append('break statement')
        if not has_base_speed:      missing.append('base_speed variable')
        if not has_kp:              missing.append('kp variable')
        if not has_p_calc:          missing.append('P = kp * position')
        if not has_left_speed:      missing.append('left_speed calculation')
        if not has_right_speed:     missing.append('right_speed calculation')
        if not has_add_subtract:    missing.append('+ and - operations for steering')

        # ── td state init ─────────────────────────────────────────────────────
        # The worker compares end_time after frame transport. Leave time to
        # return the actual verdict before it can accept a pending frame.
        start = time.time()
        td = {
            "start_time": start,
            "deadline": start + TASK_DURATION,
            "end_time": start + TASK_DURATION + 2,
            "data": {
                "code_valid":               code_valid,
                "missing":                  missing,
                "completed_verdict":        False,
                
                # Position tracking
                "start_position":           None,
                "max_distance_moved":       0.0,
                
                # MQTT message tracking
                "last_message":             None,
                
                # Ordered checkpoint tracking
                "checkpoints_hit":          [],
                "checkpoints_remaining":    list(CHECKPOINTS),
                
                # Flag image assets
                "flag":                     None,
                "flag_mask":                None,
                "flag_green":               None,
                "flag_green_mask":          None,
                "image_error":              False,
            }
        }

        # ── flag image loading (dual-path fallback) ───────────────────────────
        try:
            basepath = os.path.abspath(os.path.dirname(__file__))
            filepath = os.path.join(basepath, "auto_tests", "images", "flag_finish.jpg")
            if not os.path.exists(filepath):
                filepath = os.path.join(basepath, "images", "flag_finish.jpg")
            flag = cv2.imread(filepath)
            if flag is None:
                raise FileNotFoundError(f"flag_finish.jpg not found at {filepath}")
            flag = cv2.resize(flag, (int(flag.shape[1] / 3), int(flag.shape[0] / 3)))
            mask = cv2.bitwise_not(cv2.inRange(flag,
                                               np.array([0, 240, 0]),
                                               np.array([50, 255, 50])))
            td["data"]["flag"]      = flag
            td["data"]["flag_mask"] = mask
            flag_green = flag.copy()
            flag_green[mask > 0] = (0, 200, 0)
            td["data"]["flag_green"]      = flag_green
            td["data"]["flag_green_mask"] = mask
        except Exception as e:
            print(f"Flag load error: {e} — falling back to circle markers")
            td["data"]["image_error"] = True

    # ── code invalid notice ───────────────────────────────────────────────────
    if not td["data"]["code_valid"]:
        text = f"Code missing: {', '.join(td['data']['missing'])}"

    # ── position tracking ─────────────────────────────────────────────────────
    expired = time.time() >= td["deadline"]
    pos = None if expired else _track_route(td["data"], robot.position)

    # ── checkpoint detection (required in order) ───────────────────────────
    if pos is not None and td["data"]["checkpoints_remaining"]:
        next_cp = td["data"]["checkpoints_remaining"][0]
        dist = math.sqrt((pos[0] - next_cp[0])**2 + (pos[1] - next_cp[1])**2)
        if dist < CHECKPOINT_RADIUS:
            td["data"]["checkpoints_hit"].append(next_cp)
            td["data"]["checkpoints_remaining"].pop(0)

    # ── MQTT message parsing ──────────────────────────────────────────────────
    msg = robot.get_msg()
    if msg is not None:
        td["data"]["last_message"] = msg

    # ── live status text ──────────────────────────────────────────────────────
    if not td["data"].get("completed_verdict"):
        if td["data"]["last_message"] is not None:
            text = f"Last message: {td['data']['last_message']}"
        
        distance = td["data"].get("path_cm", 0.0)
        checkpoints_hit = len(td["data"]["checkpoints_hit"])
        total_checkpoints = len(CHECKPOINTS)
        
        if distance > 0:
            text = f"Last message: {td['data']['last_message']} | Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints}"

    # ── overlay drawing (checkpoints with flags) ──────────────────────────────
    pos_px = robot.position_px
    if pos is not None and pos_px is not None and pos[0] != 0:
        px_per_cm  = pos_px[0] / pos[0]
        radius_px  = int(CHECKPOINT_RADIUS * px_per_cm)
        flag       = td["data"]["flag"]
        flag_mask  = td["data"]["flag_mask"]
        flag_green = td["data"]["flag_green"]
        use_flag   = not td["data"]["image_error"] and flag is not None
        hits       = td["data"]["checkpoints_hit"]

        for cp_cm in CHECKPOINTS:
            cp_px = (int(cp_cm[0] * px_per_cm), int(cp_cm[1] * px_per_cm))
            hit   = cp_cm in hits
            cv2.circle(image, cp_px, radius_px, (0, 200, 0) if hit else (0, 200, 255), 1)
            
            if use_flag:
                draw_flag = flag_green if hit else flag
                half_w = draw_flag.shape[1] // 2
                half_h = draw_flag.shape[0] // 2
                r0 = cp_px[1] - half_h
                r1 = cp_px[1] + (draw_flag.shape[0] - half_h)
                c0 = cp_px[0] - half_w
                c1 = cp_px[0] + (draw_flag.shape[1] - half_w)
                if 0 <= r0 and r1 < image.shape[0] and 0 <= c0 and c1 < image.shape[1]:
                    cv2.copyTo(draw_flag, flag_mask, image[r0:r1, c0:c1])
            else:
                cv2.circle(image, cp_px, 5, (0, 200, 0) if hit else (0, 200, 255), -1)

    # ── timeout / final verdict (fires exactly once) ──────────────────────────
    if expired or not td["data"]["checkpoints_remaining"]:
        td["end_time"] = time.time()
        td["data"]["completed_verdict"] = True
        
        if not td["data"]["code_valid"]:
            result["success"]     = False
            result["score"]       = 0
            result["description"] = f"Code missing: {', '.join(td['data']['missing'])} | Score: 0"
            text = "Code validation failed."
        
        else:
            # Evaluate mission performance
            distance_moved = td["data"]["max_distance_moved"]
            robot_moved = distance_moved >= MIN_MOVEMENT_DISTANCE
            checkpoints_hit = len(td["data"]["checkpoints_hit"])
            total_checkpoints = len(CHECKPOINTS)
            
            # Success criteria
            if robot_moved and checkpoints_hit == total_checkpoints:
                result["success"]     = True
                result["score"]       = 100
                result["description"] = f"Perfect! P-controller working. Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints} | Score: 100"
                text = f"All checkpoints reached. Stopping automatically. Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints}"
            
            elif robot_moved:
                result["success"] = False
                result["score"] = int(100 * checkpoints_hit / total_checkpoints)
                result["description"] = (
                    f"Route incomplete: Checkpoints: {checkpoints_hit}/{total_checkpoints}, "
                    f"Path: {distance:.1f}cm. Follow the line through all checkpoints in order."
                )
                text = result["description"]

            else:
                # Robot didn't move
                result["success"]     = False
                result["score"]       = 0
                result["description"] = f"Robot barely moved ({distance_moved:.1f}cm) | Score: 0"
                text = "Task incomplete. Check code execution."

    if td["data"].get("completed_verdict"):
        td["data"]["final_result"] = result.copy()
        td["data"]["final_text"] = text
    return image, td, text, result


# ============================================================================
# ============================================================================


# ============================================================================
# Task 5.5: Adaptive Speed
# ============================================================================
def adaptive_speed(robot, image, td, user_code=None):
    """
    Verification for lesson: Adaptive Speed — 5.4
    Start: x=40, y=30
    Checkpoints: (105, 60), (60, 90), (80, 30) - required in order
    """

    if td is not None and td["data"].get("final_result") is not None:
        return image, td, td["data"]["final_text"], td["data"]["final_result"].copy()

    # ===== CONFIGURATION =====
    TASK_DURATION = 60
    
    # Movement tracking
    MIN_MOVEMENT_DISTANCE = 10.0  # cm - anti-cheat minimum
    
    # Checkpoints required in order, matching the lesson lap
    CHECKPOINT_RADIUS = 10.0  # cm
    CHECKPOINTS = [(105, 60), (60, 90), (80, 30)]  # Full lap challenge
    # =========================

    # ── default result and text ───────────────────────────────────────────────
    result = {
        "success": True,
        "description": "You are amazing! The Robot has completed the assignment",
        "score": 100
    }
    text = "Waiting for messages..."

    image = robot.draw_info(image)

    # ── first-frame initialisation ────────────────────────────────────────────
    if td is None:
        # ── code validation ───────────────────────────────────────────────────
        lines        = user_code.split('\n') if user_code else []
        active_lines = [line.split('#')[0] for line in lines]
        active_code  = '\n'.join(active_lines)

        has_while_true      = 'while True' in active_code
        has_analog_read     = 'analog_read_all()' in active_code
        has_track_line      = 'track_line()' in active_code
        has_max_check       = has_line_loss_failsafe(active_code)
        has_robot_stop      = 'robot.stop()' in active_code
        has_break           = 'break' in active_code
        
        # P-controller checks
        has_kp         = 'kp' in active_code or 'Kp' in active_code or 'KP' in active_code
        has_p_calc     = '* position' in active_code  # P = kp * position
        has_left_speed = 'left_speed' in active_code
        has_right_speed = 'right_speed' in active_code
        has_add_subtract = ('+' in active_code and '-' in active_code)
        
        # NEW: Adaptive speed checks
        has_max_speed      = 'max_speed' in active_code
        has_braking_force  = 'braking_force' in active_code
        has_dynamic_speed  = 'dynamic_speed' in active_code
        has_abs_function   = 'abs(position)' in active_code or 'abs( position)' in active_code
        has_int_wrapper    = 'int(' in active_code  # Check for int() usage
        
        # Should NOT have base_speed (replaced by adaptive speed)
        has_base_speed = 'base_speed' in active_code
        
        code_valid = (
            has_while_true and has_analog_read and has_track_line
            and has_max_check and has_robot_stop and has_break
            and has_kp and has_p_calc
            and has_left_speed and has_right_speed and has_add_subtract
            and has_max_speed and has_braking_force and has_dynamic_speed
            and has_abs_function and has_int_wrapper
            and not has_base_speed  # Should NOT have base_speed
        )

        missing = []
        if not has_while_true:      missing.append('while True loop')
        if not has_analog_read:     missing.append('analog_read_all()')
        if not has_track_line:      missing.append('track_line()')
        if not has_max_check:       missing.append('max(sensor_array) < 700 failsafe')
        if not has_robot_stop:      missing.append('robot.stop()')
        if not has_break:           missing.append('break statement')
        if not has_kp:              missing.append('kp variable')
        if not has_p_calc:          missing.append('P = kp * position')
        if not has_left_speed:      missing.append('left_speed calculation')
        if not has_right_speed:     missing.append('right_speed calculation')
        if not has_add_subtract:    missing.append('+ and - operations for steering')
        if not has_max_speed:       missing.append('max_speed variable')
        if not has_braking_force:   missing.append('braking_force variable')
        if not has_dynamic_speed:   missing.append('dynamic_speed calculation')
        if not has_abs_function:    missing.append('abs(position) function')
        if not has_int_wrapper:     missing.append('int() wrapper for speeds')
        if has_base_speed:          missing.append('remove base_speed (use dynamic_speed)')

        # ── td state init ─────────────────────────────────────────────────────
        # The worker compares end_time after frame transport. Leave time to
        # return the actual verdict before it can accept a pending frame.
        start = time.time()
        td = {
            "start_time": start,
            "deadline": start + TASK_DURATION,
            "end_time": start + TASK_DURATION + 2,
            "data": {
                "code_valid":               code_valid,
                "missing":                  missing,
                "completed_verdict":        False,
                
                # Position tracking
                "start_position":           None,
                "max_distance_moved":       0.0,
                
                # MQTT message tracking
                "last_message":             None,
                
                # Checkpoint tracking
                "checkpoints_hit":          [],
                "checkpoints_remaining":    list(CHECKPOINTS),
                
                # Flag image assets
                "flag":                     None,
                "flag_mask":                None,
                "flag_green":               None,
                "flag_green_mask":          None,
                "image_error":              False,
            }
        }

        # ── flag image loading (dual-path fallback) ───────────────────────────
        try:
            basepath = os.path.abspath(os.path.dirname(__file__))
            filepath = os.path.join(basepath, "auto_tests", "images", "flag_finish.jpg")
            if not os.path.exists(filepath):
                filepath = os.path.join(basepath, "images", "flag_finish.jpg")
            flag = cv2.imread(filepath)
            if flag is None:
                raise FileNotFoundError(f"flag_finish.jpg not found at {filepath}")
            flag = cv2.resize(flag, (int(flag.shape[1] / 3), int(flag.shape[0] / 3)))
            mask = cv2.bitwise_not(cv2.inRange(flag,
                                               np.array([0, 240, 0]),
                                               np.array([50, 255, 50])))
            td["data"]["flag"]      = flag
            td["data"]["flag_mask"] = mask
            flag_green = flag.copy()
            flag_green[mask > 0] = (0, 200, 0)
            td["data"]["flag_green"]      = flag_green
            td["data"]["flag_green_mask"] = mask
        except Exception as e:
            print(f"Flag load error: {e} — falling back to circle markers")
            td["data"]["image_error"] = True

    # ── code invalid notice ───────────────────────────────────────────────────
    if not td["data"]["code_valid"]:
        text = f"Code missing: {', '.join(td['data']['missing'])}"

    # ── position tracking ─────────────────────────────────────────────────────
    expired = time.time() >= td["deadline"]
    pos = None if expired else _track_route(td["data"], robot.position)

    # ── checkpoint detection ───────────────────────────
    if pos is not None and td["data"]["checkpoints_remaining"]:
        next_cp = td["data"]["checkpoints_remaining"][0]
        dist = math.sqrt((pos[0] - next_cp[0])**2 + (pos[1] - next_cp[1])**2)
        if dist < CHECKPOINT_RADIUS:
            td["data"]["checkpoints_hit"].append(next_cp)
            td["data"]["checkpoints_remaining"].pop(0)

    # ── MQTT message parsing ──────────────────────────────────────────────────
    msg = robot.get_msg()
    if msg is not None:
        td["data"]["last_message"] = msg

    # ── live status text ──────────────────────────────────────────────────────
    if not td["data"].get("completed_verdict"):
        if td["data"]["last_message"] is not None:
            text = f"Last message: {td['data']['last_message']}"
        
        distance = td["data"].get("path_cm", 0.0)
        checkpoints_hit = len(td["data"]["checkpoints_hit"])
        total_checkpoints = len(CHECKPOINTS)
        
        if distance > 0:
            text = f"Last message: {td['data']['last_message']} | Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints}"

    # ── overlay drawing (checkpoints with flags) ──────────────────────────────
    pos_px = robot.position_px
    if pos is not None and pos_px is not None and pos[0] != 0:
        px_per_cm  = pos_px[0] / pos[0]
        radius_px  = int(CHECKPOINT_RADIUS * px_per_cm)
        flag       = td["data"]["flag"]
        flag_mask  = td["data"]["flag_mask"]
        flag_green = td["data"]["flag_green"]
        use_flag   = not td["data"]["image_error"] and flag is not None
        hits       = td["data"]["checkpoints_hit"]

        for cp_cm in CHECKPOINTS:
            cp_px = (int(cp_cm[0] * px_per_cm), int(cp_cm[1] * px_per_cm))
            hit   = cp_cm in hits
            cv2.circle(image, cp_px, radius_px, (0, 200, 0) if hit else (0, 200, 255), 1)
            
            if use_flag:
                draw_flag = flag_green if hit else flag
                half_w = draw_flag.shape[1] // 2
                half_h = draw_flag.shape[0] // 2
                r0 = cp_px[1] - half_h
                r1 = cp_px[1] + (draw_flag.shape[0] - half_h)
                c0 = cp_px[0] - half_w
                c1 = cp_px[0] + (draw_flag.shape[1] - half_w)
                if 0 <= r0 and r1 < image.shape[0] and 0 <= c0 and c1 < image.shape[1]:
                    cv2.copyTo(draw_flag, flag_mask, image[r0:r1, c0:c1])
            else:
                cv2.circle(image, cp_px, 5, (0, 200, 0) if hit else (0, 200, 255), -1)

    # ── timeout / final verdict (fires exactly once) ──────────────────────────
    if expired or not td["data"]["checkpoints_remaining"]:
        td["end_time"] = time.time()
        td["data"]["completed_verdict"] = True
        
        if not td["data"]["code_valid"]:
            result["success"]     = False
            result["score"]       = 0
            result["description"] = f"Code missing: {', '.join(td['data']['missing'])} | Score: 0"
            text = "Code validation failed."
        
        else:
            # Evaluate mission performance
            distance_moved = td["data"]["max_distance_moved"]
            robot_moved = distance_moved >= MIN_MOVEMENT_DISTANCE
            checkpoints_hit = len(td["data"]["checkpoints_hit"])
            total_checkpoints = len(CHECKPOINTS)
            
            # Success criteria
            if robot_moved and not td["data"]["checkpoints_remaining"]:
                result["success"]     = True
                result["score"]       = 100
                result["description"] = f"Perfect! Adaptive speed controller working. Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints} | Score: 100"
                text = f"All checkpoints reached. Stopping automatically. Path: {distance:.1f}cm, Checkpoints: {checkpoints_hit}/{total_checkpoints}"
            
            elif robot_moved:
                result.update(success=False, score=int(100 * checkpoints_hit / total_checkpoints),
                              description=f"Route incomplete: Checkpoints: {checkpoints_hit}/{total_checkpoints}, Path: {distance:.1f}cm")
                text = result["description"]

            else:
                # Robot didn't move
                result["success"]     = False
                result["score"]       = 0
                result["description"] = f"Task incomplete. Robot barely moved ({distance_moved:.1f}cm) | Score: 0"
                text = "Task incomplete. Check code execution."

    if td["data"].get("completed_verdict"):
        td["data"]["final_result"] = result.copy()
        td["data"]["final_text"] = text
    return image, td, text, result


def has_line_loss_failsafe(code):
    """Match the lesson's threshold without depending on Python whitespace."""
    return bool(re.search(r"\bmax\s*\([^)]*\)\s*<\s*700(?:\.0*)?\b", code))
