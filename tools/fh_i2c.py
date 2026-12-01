#!/usr/bin/env python3
"""Software I2C on the Fit-Here through FH-MOS (commands 60..62 of
firmware/morseos/ports/fit-here/main.c).

usage: fh_i2c.py OP [OP ...]      all in one connection
  scan:SDA:SCL                  devices that answer, e.g. scan:18:20
  read:SDA:SCL:ADDR:REG[:N]     N registers (1..16) from REG, hex ADDR/REG, e.g. read:32:33:44:00:4
  write:SDA:SCL:ADDR:REG:VAL    e.g. write:32:33:44:01:08
  sleep:SECONDS
Pins are decimal P numbers. Only P11 P16 P17 P18 P20 P24 P26 P27 P32 P33 are accepted.
"""
import os
import sys
import time

from gi.repository import GLib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fh_draw import Screen  # noqa: E402


class I2C(Screen):
    def __init__(self):
        self.bytes = []
        super().__init__((0, 0))

    def on_event(self, interface, changed, _invalidated):
        if "Value" in changed and len(changed["Value"]) == 1:
            self.bytes.append(int(changed["Value"][0]))

    def ask(self, cmd, done, timeout=6):
        self.bytes = []
        self.band.write(cmd)
        context = GLib.MainContext.default()
        deadline = time.time() + timeout
        while not done(self.bytes):
            if time.time() > deadline:
                return None
            if not context.iteration(False):
                time.sleep(0.002)
        return self.bytes


def main():
    ops = sys.argv[1:]
    if not ops:
        sys.exit(__doc__)
    bus = I2C()
    for op in ops:
        f = op.split(":")
        if f[0] == "sleep":
            time.sleep(float(f[1]))
            continue
        sda, scl = int(f[1]), int(f[2])
        if f[0] == "scan":
            r = bus.ask([0x60, sda, scl], lambda b: b and b[-1] in (0xff, 0xfe))
            if r is None:
                print(op, "no answer")
            elif r[1:2] == [0xee]:
                print(op, "not a bus (line low)" if r[-1] == 0xff else "refused")
            else:
                print(op, "found:", " ".join(f"{a:02x}" for a in r[1:-1]) or "nothing")
        elif f[0] == "read":
            addr, reg = int(f[3], 16), int(f[4], 16)
            n = int(f[5]) if len(f) > 5 else 1
            r = bus.ask([0x61, sda, scl, addr, reg, n],
                        lambda b: len(b) >= 1 + n, timeout=3)
            if r is None and bus.bytes == [0x61, 0xee]:
                print(op, "no answer from device")
            elif r is None:
                print(op, "no reply")
            else:
                print(op, "=", " ".join(f"{v:02x}" for v in r[1:1 + n]))
        elif f[0] == "write":
            addr, reg, val = int(f[3], 16), int(f[4], 16), int(f[5], 16)
            r = bus.ask([0x62, sda, scl, addr, reg, val], lambda b: len(b) >= 2)
            print(op, "ok" if r and r[1] == 0 else "failed")
    bus.band.dev1.Disconnect()


if __name__ == "__main__":
    main()
