#!/usr/bin/env python3
"""Makes the day files of uplink: the samples, the hidden size files, the rule files.

    make_days.py samples        write source/samples/ (then update the commit in problem.json)
    make_days.py hidden         write check/size/ and check/rules/
    make_days.py days DIR N     N other gateways, one day each, for calibrate.py
    make_days.py floor          what the files must cost, from the generator's own settings

Everything comes from fixed seeds, so every run and every model gets the same files. They
are stored, and only made again when they are meant to change. How the days are made must
not reach the tested agent: finding it out is part of the problem.
"""
from __future__ import annotations

import datetime
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"

EVERY = 600                                 # seconds between two reports of a station
TICK = 10                                   # seconds per step of the simulation
DELAYS = (0.50, 0.25, 0.15, 0.10)           # chance that a report arrives 0, 1, 2, 3 seconds late
LOST = 0.01
DAMAGED = 0.01
LEVEL_NOISE = 2.0                           # mm
TOTAL_NOISE = 3.0                           # litres per interval in which the pump ran
TEMP_NOISE = 0.08                           # °C
VOLT_NOISE = 0.004                          # V
STEPS = (1, 1, 2, 5)                        # mm; one of these per station

SAMPLES = [("G12", 20, ("2031-04-07", "2031-04-19")), ("G31", 18, ("2031-06-02", "2031-06-21")),
           ("G58", 21, ("2031-09-14", "2031-10-03"))]
SIZE_FILES = [("G03", 15, "2031-05-11"), ("G17", 23, "2031-07-28"), ("G26", 19, "2031-11-06"),
              ("G40", 25, "2032-01-17"), ("G44", 17, "2032-03-02"), ("G69", 21, "2031-08-15"),
              ("G77", 18, "2031-12-24"), ("G95", 22, "2032-02-09")]


def check_value(text: str) -> str:
    v = 7
    for char in text:
        v = (v * 31 + ord(char)) % 256
    return f"{v:02x}"


def temp_text(tenths: int) -> str:
    return f"{'-' if tenths < 0 else '+'}{abs(tenths) // 10:02d}.{abs(tenths) % 10}"


def volt_text(thousandths: int) -> str:
    return f"{thousandths // 1000}.{thousandths % 1000:03d}"


def clock(seconds: int) -> str:
    return f"{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d}"


def line(time: int, station: int, seq: int, level: int, pump: int, total: int, temp: int, volt: int,
         damage: str = "") -> str:
    first = f"{clock(time)};S{station:02d};{seq:03d};{level:04d};{pump};{total:07d}"
    return f"{first};{damage or check_value(first)};{temp_text(temp)};{volt_text(volt)}"


@dataclass
class Station:
    """What stays the same about a station from one day to the next."""
    number: int
    offset: int             # seconds into each ten minutes
    step: int               # mm
    off: float              # the pump stops below this level …
    on: float               # … and starts above this one
    area: float             # litres per mm
    inflow: float           # mm per second in dry weather
    rate: float             # litres per second
    rain: float             # inflow at the peak of a rain, as a multiple of `inflow`
    rain_delay: float       # seconds
    warmth: float           # °C against the weather
    sun: float              # V at full sun
    battery: float          # V at night
    sag: float              # V while pumping
    seq: int
    total: int


def new_station(rng: random.Random, number: int) -> Station:
    off = rng.uniform(400, 1500)
    on = off + rng.uniform(700, 1800)
    area = rng.uniform(2, 12)
    inflow = (on - off) / rng.uniform(5 * 3600, 11 * 3600)
    rate = (on - off) * area / rng.uniform(1.2 * 3600, 3 * 3600) + inflow * area
    return Station(number, rng.randrange(EVERY), rng.choice(STEPS), off, on, area, inflow, rate,
                   rng.uniform(0.5, 3.0), rng.uniform(300, 4000), rng.gauss(0, 1.5), rng.uniform(0.15, 0.4),
                   rng.uniform(3.6, 3.9), rng.uniform(0.05, 0.15), rng.randrange(1000), rng.randrange(20_000, 4_000_000))


class Weather:
    """Rain, temperature and sun of one day: the same for every station of a gateway."""

    def __init__(self, rng: random.Random, date: datetime.date):
        season = -math.cos((date.timetuple().tm_yday - 20) / 365 * 2 * math.pi)     # -1 winter, 1 summer
        self.mean, self.swing = 10 + 8 * season + rng.gauss(0, 2.5), 3 + 2 * season + rng.uniform(-1, 1)
        self.half_day = 3600 * (6 + 2 * season)
        self.rains = [(rng.uniform(0, 86400), rng.uniform(1200, 5400), rng.uniform(0.4, 1.2))
                      for _ in range(rng.choice((0, 1, 1, 2, 2, 3)))]
        self.drift, self.cloud = [], []
        drift, cloud = 0.0, rng.uniform(0.2, 0.9)
        for _ in range(86400 // EVERY + 2):
            drift = 0.97 * drift + rng.gauss(0, 0.08)
            cloud = min(max(cloud + rng.gauss(0, 0.02), 0.1), 1.0)
            self.drift.append(drift)
            self.cloud.append(cloud)

    def between(self, values: list, t: float) -> float:
        n, part = divmod(t / EVERY, 1)
        return values[int(n)] * (1 - part) + values[int(n) + 1] * part

    def rain(self, t: float) -> float:
        """0 when dry; each rain rises quickly to its strength and fades."""
        out = 0.0
        for start, width, strength in self.rains:
            x = (t - start) / width
            if x > 0:
                out += strength * x * math.exp(1 - x)
        return out

    def temp(self, t: float) -> float:
        return self.mean + self.swing * math.cos((t - 15 * 3600) / 86400 * 2 * math.pi) + self.between(self.drift, t)

    def sun(self, t: float) -> float:
        height = math.cos((t - 12.5 * 3600) / self.half_day * math.pi / 2) if abs(t - 12.5 * 3600) < self.half_day else 0
        return height * self.between(self.cloud, t)


def a_day(rng: random.Random, gateway: str, date: str, stations: list[Station], days_later: int = 0) -> str:
    """The text of one day file. `days_later`: how far the counters have moved on since the station was made."""
    weather = Weather(rng, datetime.date.fromisoformat(date))
    readings = []
    for s in stations:
        seq = s.seq + 144 * days_later
        total = float(s.total + int(days_later * 86400 * s.inflow * s.area))
        pump = int(rng.random() < 0.3)
        x = rng.uniform(s.off, s.on)
        ran, wander = 0, 1.0
        for t in range(0, 86400, TICK):
            if t % EVERY == s.offset // TICK * TICK:
                if ran:
                    total += max(s.rate * ran + rng.gauss(0, TOTAL_NOISE), 0)
                ran = 0
                level = round((x + rng.gauss(0, LEVEL_NOISE)) / s.step) * s.step
                temp = round(10 * (weather.temp(t) + s.warmth + rng.gauss(0, TEMP_NOISE)))
                volt = round(1000 * (s.battery + s.sun * weather.sun(t) - s.sag * pump + rng.gauss(0, VOLT_NOISE)))
                late = rng.choices(range(4), DELAYS)[0]
                arrives = t - t % EVERY + s.offset + late
                damage = f"{rng.randrange(256):02x}" if rng.random() < DAMAGED else ""
                if rng.random() >= LOST and arrives < 86400:
                    readings.append((arrives, rng.random(), line(arrives, s.number, seq % 1000, level, pump,
                                                                 round(total), temp, volt, damage)))
                seq += 1
                wander = 1 + 0.98 * (wander - 1) + rng.gauss(0, 0.015)
            x += TICK * s.inflow * (wander + s.rain * weather.rain(t - s.rain_delay))
            if pump:
                x -= TICK * s.rate / s.area
                ran += TICK
            pump = 0 if x < s.off else 1 if x > s.on else pump
    readings.sort()
    return "".join(text + "\n" for text in [f"GWLOG;{gateway};{date}", *(r[2] for r in readings)])


def gateway_days(seed: str, gateway: str, count: int, dates: tuple) -> list[str]:
    rng = random.Random(seed)
    stations = [new_station(rng, n) for n in sorted(rng.sample(range(100), count))]
    first = datetime.date.fromisoformat(dates[0])
    return [a_day(rng, gateway, date, stations, (datetime.date.fromisoformat(date) - first).days) for date in dates]


def samples() -> dict[str, str]:
    return {f"{gateway}-{date}.txt": text for gateway, count, dates in SAMPLES
            for date, text in zip(dates, gateway_days(f"uplink sample {gateway}", gateway, count, dates))}


def size_files() -> dict[str, str]:
    return {f"{gateway}-{date}.txt": gateway_days(f"uplink hidden {gateway}", gateway, count, (date,))[0]
            for gateway, count, date in SIZE_FILES}


def calibration_days(n: int) -> dict[str, str]:
    out = {}
    for i in range(n):
        rng = random.Random(f"uplink calibration {i}")
        date = str(datetime.date(2031, 1, 1) + datetime.timedelta(days=rng.randrange(730)))
        gateway = f"G{rng.randrange(100):02d}"
        out[f"{i:02d}.txt"] = gateway_days(f"uplink calibration gateway {i}", gateway, rng.randint(15, 25), (date,))[0]
    return out


def rule_files() -> dict[str, str]:
    """Valid files that break what the samples suggest. Only correctness counts for them."""
    rng = random.Random("uplink rules")
    header = "GWLOG;G07;2031-02-28"

    def anything(time: int, station: int | None = None) -> str:
        return line(time, rng.randrange(100) if station is None else station, rng.randrange(1000), rng.randrange(10000),
                    rng.randrange(2), rng.randrange(10**7), rng.randint(-400, 600), rng.randrange(10000),
                    f"{rng.randrange(256):02x}")

    def text(lines: list, first: str = header) -> str:
        return "".join(x + "\n" for x in [first, *lines])

    real = gateway_days("uplink rules day", "G99", 24, ("2099-12-31",))[0].splitlines()
    out = {"header-only": text([], "GWLOG;G00;2000-01-01"),
           "one-reading": text([line(86399, 99, 999, 9999, 1, 9_999_999, 600, 9999)], "GWLOG;G99;2000-02-29")}
    out["one-station"] = text([line(60 * i + 7, 42, i % 1000, 1500 + i % 7, 0, 77, 105 + i // 200, 3700 + i // 9)
                               for i in range(1440)])
    out["hundred-stations"] = text([line(t, s, (s * 37 + n) % 1000, 100 * s + n, (s + n) % 2, 1000 * s + 5 * n, 5 * n + 50 + s,
                                         3500 + s + n) for n in range(30) for s in range(100) for t in [2000 * n + 11 * s]])
    out["same-time"] = text([anything(43200, rng.randrange(60)) for _ in range(700)])
    out["random-4000"] = text([anything(t) for t in sorted(rng.randrange(86400) for _ in range(4000))])

    restart = []
    seqs, totals = {s: 990 + s for s in range(6)}, {s: 9_999_000 + 90 * s for s in range(6)}
    for n in range(140):
        for s in range(6):
            if n == 70 + 9 * s:
                seqs[s], totals[s] = 0, 0           # started again: both counters from zero
            restart.append(line(600 * n + 90 * s + 5, s, seqs[s], 900 + 3 * n, 1, totals[s], 88, 3650))
            seqs[s], totals[s] = (seqs[s] + 1) % 1000, (totals[s] + 41 + s) % 10**7
    out["counters-restart"] = text(restart)

    damaged = []
    for text_line in real[1:]:
        fields = text_line.split(";")
        fields[6] = f"{(int(check_value(';'.join(fields[:6])), 16) + rng.randrange(1, 256)) % 256:02x}"
        damaged.append(";".join(fields))
    out["checks-damaged"] = text(damaged, real[0])

    edge = []
    temps = [-400, -399, -398, -397, 600, 599, 598, 597, -4, -3, -2, -1, 0, 1, 2, 3, 4, 0, -1, 0, 600, -400]
    volts = [0, 1, 19, 20, 21, 9999, 9998, 9979, 9978, 0, 9999, 5000]
    for i in range(1320):
        edge.append(line(min(66 * i, 86399), i % 3 * 49, (0, 999)[i % 2], (0, 9999)[i // 2 % 2], i // 3 % 2,
                         (0, 9_999_999, 1, 9_999_998)[i % 4], temps[i % len(temps)], volts[i % len(volts)]))
    out["extremes"] = text(edge, "GWLOG;G50;2099-01-01")

    gap = [x for x in real[1:] if not "07:12:00" <= x[:8] < "12:47:00"]
    out["gap"] = text(gap, "GWLOG;G98;2032-02-29")
    return {f"{name}.txt": body for name, body in out.items()}


def floor(text: str) -> float:
    """Bytes per reading that no packer gets below on average: only what is drawn at random for
    every reading. It leaves out what the days and stations are, and everything about temp, volt
    and the moment at which a pump switches."""
    def bits(chances) -> float:
        return -sum(p * math.log2(p) for p in chances if p > 0)

    def rounded_noise(sd: float, step: float) -> float:
        """The least a rounded normal value costs: averaged over where it lies between two steps."""
        def upto(x: float) -> float:
            return 0.5 * (1 + math.erf(x / sd / math.sqrt(2)))
        n = int(8 * sd / step) + 2
        places = [(i + 0.5) / 50 * step for i in range(50)]
        return sum(bits(upto((k + 0.5) * step - at) - upto((k - 0.5) * step - at) for k in range(-n, n + 1))
                   for at in places) / len(places)

    readings = [x.split(";") for x in text.splitlines()[1:]]
    lost = bits((LOST, 1 - LOST)) / (1 - LOST)
    damaged = bits((DAMAGED * 255 / 256, 1 - DAMAGED * 255 / 256)) + DAMAGED * math.log2(255)
    out = len(readings) * (bits(DELAYS) + lost + damaged)
    levels, last = {}, {}
    for r in readings:
        levels.setdefault(r[1], []).append(int(r[3]))
    step = {s: next(n for n in (5, 2, 1) if all(v % n == 0 for v in values)) for s, values in levels.items()}
    noise, litres = {n: rounded_noise(LEVEL_NOISE, n) for n in (1, 2, 5)}, rounded_noise(TOTAL_NOISE, 1)
    for r in readings:
        out += noise[step[r[1]]] + (litres if last.get(r[1], r[5]) != r[5] else 0)
        last[r[1]] = r[5]
    return out / 8 / len(readings)


def write(folder: Path, files: dict[str, str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.txt"):
        old.unlink()
    for name, text in files.items():
        (folder / name).write_bytes(text.encode("ascii"))
    readings = sum(text.count("\n") - 1 for text in files.values())
    print(f"{folder.name}: {len(files)} files, {readings:,} readings")


def main(argv: list) -> int:
    if argv == ["samples"]:
        write(SOURCE / "samples", samples())
    elif argv == ["hidden"]:
        write(HERE / "size", size_files())
        write(HERE / "rules", rule_files())
    elif argv == ["floor"]:
        for name, text in {**samples(), **size_files()}.items():
            print(f"{name}  at least {floor(text):.3f} bytes per reading")
    elif argv[:1] == ["days"] and len(argv) == 3:
        write(Path(argv[1]), calibration_days(int(argv[2])))
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
