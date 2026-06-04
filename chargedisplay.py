from machine import Pin
import time
import _thread


class ChargingDisplay:

    charge_disp_indices = {
        0: (0, 1),
        1: (0, 2),
        2: (0, 3),
        3: (0, 4),
        4: (1, 0),
        5: (1, 2),
        6: (1, 3),
        7: (1, 4),
        8: (2, 0),
        9: (2, 1),
        10: (2, 3),
        11: (2, 4),
        12: (3, 0),
        13: (3, 1),
        14: (3, 2),
        15: (3, 4),
        16: (4, 0),
        17: (4, 1),
        18: (4, 2),
        19: (4, 3),
    }

    digits_right = {
        0: [0, 1, 2, 4, 8, 12],
        1: [1, 4],
        2: [0, 4, 16, 2, 8],
        3: [0, 4, 16, 1, 8],
        4: [12, 16, 4, 1],
        5: [0, 12, 16, 1, 8],
        6: [0, 12, 16, 2, 1, 8],
        7: [0, 4, 1],
        8: [0, 4, 12, 16, 2, 1, 8],
        9: [0, 4, 12, 16, 1, 8],
    }

    digits_left = {
        0: [5, 9, 18, 14, 17, 13],
        1: [9, 14],
        2: [5, 9, 19, 17, 13],
        3: [5, 9, 19, 14, 13],
        4: [18, 19, 9, 14],
        5: [5, 18, 19, 14, 13],
        6: [5, 18, 19, 17, 13, 14],
        7: [5, 9, 14],
        8: [5, 9, 18, 19, 17, 14, 13],
        9: [5, 9, 18, 19, 14, 13],
    }

    digits_1 = {
        1: [10, 6]
    }

    def __init__(self, gpios, hz=200):
        self.pins = [Pin(g, Pin.IN) for g in gpios]

        self.hz = hz
        self.delay = 1 / hz

        # immutable frame (thread-safe snapshot)
        self.frame = frozenset()

        self._running = True
        _thread.start_new_thread(self._loop, ())

    # ------------------------
    # Public API
    # ------------------------

    def light_segments(self, indices):
        self.frame = frozenset(indices)

    def display_value(self, value, percent=True, charging=False):
        if value > 100:
            value = 100
        elif value < 0:
            value = 0

        digit_1 = value // 100
        digit_2 = (value // 10) % 10
        digit_3 = value % 10

        segments = set()

        # hundreds digit (only supports 1)
        if digit_1 == 1:
            segments.update(self.digits_1[1])

        segments.update(self.digits_left[digit_2])
        segments.update(self.digits_right[digit_3])

        if percent:
            segments.add(7)

        if charging:
            segments.add(11)

        self.frame = frozenset(segments)

    def clear(self):
        self.frame = frozenset()

    # ------------------------
    # Internal driver
    # ------------------------

    def _all_off(self):
        for p in self.pins:
            p.init(Pin.IN)

    def _scan_once(self):
        frame = self.frame  # atomic snapshot

        if not frame:
            self._all_off()
            time.sleep_us(1000)
            return

        frame_length = len(frame)
        slice_time = max(200, int(1000 / frame_length))

        for idx in frame:
            self._all_off()

            hi, lo = self.charge_disp_indices[idx]

            self.pins[hi].init(Pin.OUT)
            self.pins[hi].value(1)

            self.pins[lo].init(Pin.OUT)
            self.pins[lo].value(0)

            time.sleep_us(slice_time)

        self._all_off()

    def _loop(self):
        while self._running:
            self._scan_once()
            time.sleep(self.delay)

    def stop(self):
        self._running = False
        self._all_off()

cd = ChargingDisplay([11, 12, 13, 14, 15], hz=100)
while True:
    for i in range(1, 101):
        cd.display_value(i, i%2 == 0, i%3 == 0)
        time.sleep(0.1)
