#!/usr/bin/env python3
"""Set the MorseOS alarms on the Fit-Here (FH-MOS, 0.8.17-fh5 or later).

usage: fh_alarms.py                          list the alarms
       fh_alarms.py 07:00 [MON TUE ...]      add, or change the days of that time
                                             (no days = every day; DAILY, ONCE also accepted)
       fh_alarms.py -07:00                   remove that alarm
       fh_alarms.py --clear                  remove all alarms

Every run also sets the band's clock from this PC (local time, command 51): the alarms ring only
once the clock is set. At most 8 alarms; they live in RAM and are lost when the band resets
(flat battery included), so set them again after that. Needs the adapter free.
"""
import os
import struct
import sys
import time

from gi.repository import GLib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fh_draw import Screen  # noqa: E402

DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
DAILY = 0x7F


def days_text(days):
    if days == DAILY:
        return "every day"
    if not days:
        return "once"
    return " ".join(d for i, d in enumerate(DAYS) if days >> i & 1)


def parse_time(text):
    try:
        hour, minute = (int(x) for x in text.split(":"))
    except ValueError:
        sys.exit(f"bad time {text!r}: use HH:MM")
    if not (0 <= hour < 24 and 0 <= minute < 60):
        sys.exit(f"bad time {text!r}")
    return hour, minute


def parse_days(words):
    if not words:
        return DAILY
    days = 0
    for w in words:
        w = w.upper()
        if w == "DAILY":
            days = DAILY
        elif w == "ONCE":
            pass
        elif w[:3] in DAYS:
            days |= 1 << DAYS.index(w[:3])
        else:
            sys.exit(f"bad day {w!r}: MON TUE WED THU FRI SAT SUN, DAILY or ONCE")
    return days


class Alarms(Screen):
    def __init__(self):
        self.bytes = []
        super().__init__((0, 0))

    def on_event(self, interface, changed, _invalidated):
        if "Value" in changed and len(changed["Value"]) == 1:
            self.bytes.append(int(changed["Value"][0]))

    def ask(self, data, done):
        """Send data, then collect the notified bytes until done(bytes) is true."""
        self.bytes = []
        self.band.write(data)
        context = GLib.MainContext.default()
        deadline = time.time() + 5
        while not done(self.bytes):
            if time.time() > deadline:
                sys.exit("no answer from the firmware: is it 0.8.17-fh5 or later?")
            if not context.iteration(False):
                time.sleep(0.002)
        return self.bytes

    def command(self, data):
        reply = self.ask(data, lambda b: len(b) >= 2)
        return reply[0] == data[0] and reply[1] == 0

    def list(self):
        reply = self.ask([0x55], lambda b: len(b) >= 2 and (len(b) - 2) % 3 == 0 and b[-1] == 0xFF)
        body = reply[1:-1]
        return [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]


def main():
    args = sys.argv[1:]
    band = Alarms()
    now = int(time.time()) + time.localtime().tm_gmtoff
    band.band.write([0x51] + list(struct.pack("<I", now)))
    if args == ["--clear"]:
        band.command([0x54])
        print("all alarms removed")
    elif args and args[0].startswith("-"):
        hour, minute = parse_time(args[0][1:])
        if not band.command([0x53, hour, minute]):
            print(f"no alarm at {hour:02}:{minute:02}")
    elif args:
        hour, minute = parse_time(args[0])
        if not band.command([0x52, hour, minute, parse_days(args[1:])]):
            print("refused: already 8 alarms?")
    alarms = band.list()
    if not alarms:
        print("no alarms")
    for hour, minute, days in alarms:
        print(f"{hour:02}:{minute:02}  {days_text(days)}")
    band.band.dev1.Disconnect()


if __name__ == "__main__":
    main()
