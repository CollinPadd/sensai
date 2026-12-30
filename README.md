# sensai

**An agent that perceives its own substrate.**

> **Start with the story:** [The laptop with no screen](BACKGROUND.md). Two orange cats, a Claude session
> learning to tell them apart, and the prompt for saving a chat's character before it fades.

A sibling to [sensorium](../sensorium), and its inverse. Sensorium is *exteroception* —
it reaches outward over USB, BLE, mDNS and MQTT to things that are not itself. sensai is
*interoception*: the agent's body is the instrument, and the thing being observed is the
machine it is running on.

---

## The idea, stated precisely

An AI unit running on physical hardware is a homeostatic system. It has regulated
variables — die temperature, core voltage, cell voltage, memory pressure — and it has
regulators that hold them inside bounds: fan curves, DVFS governors, charge controllers,
thermal throttling, the page allocator. Those regulators work without the agent's
knowledge or consent.

The naive instrument reads the regulated variable. That is the wrong one, because a
working controller holds it constant by construction. A laptop that sat at 65 °C last
year and sits at 65 °C today has told you nothing.

**Read the control effort instead.** Temperature is flat because the fan is spinning
faster to keep it there. The constant is not the signal; the work being done to maintain
the constant is. In physiology this is *allostatic load* — the cumulative cost of staying
in range — and it is the quantity that actually degrades.

| Regulated variable | Regulator | What to measure instead |
|---|---|---|
| Die temperature | fan curve, DVFS | fan RPM and clock ceiling **at matched load and ambient** |
| Throughput | turbo, thermal budget | time-to-throttle from a cold start |
| Cell voltage | charge controller | voltage sag under a known load step |
| Memory availability | page allocator | reclaim rate and swap pressure at matched workload |
| Data integrity | ECC, wear levelling | correction rate per TB read |

## Intermolecular forces, and why they are the subject

The agent cannot see a molecule. It can see what molecules do over months.

Nearly every way a computer dies is a slow molecular process with a macroscopic
signature, separated from its cause by a timescale long enough that no single measurement
reveals it. This is exactly the regime where a long-running agent with tiered memory has
an advantage over a monitoring dashboard: the signal only exists in the derivative, over
a span longer than anyone watches.

| Molecular process | Mechanism | Observable signature |
|---|---|---|
| **SEI layer growth** (Li-ion) | solvent reduction at the anode consumes lithium and thickens a passivating film | capacity fade; rising internal resistance → deeper voltage sag under the same load step |
| **Thermal paste pump-out** | thermal cycling drives phase separation and bleed; capillary and van der Waals forces lose to differential expansion | rising thermal resistance → same load, higher ΔT, earlier throttle |
| **Solder joint fatigue** | CTE mismatch between die, substrate and board drives plastic strain each thermal cycle | intermittent faults correlated with cycle count, not uptime |
| **Electromigration** | momentum transfer from conducting electrons displaces metal atoms in interconnects | slow Vmin shift; instability that appears first at low voltage |
| **Electrolyte dry-out** | vapour loss through the seal raises ESR | power-rail ripple; instability under transient load |
| **NAND oxide wear** | charge trapping in the tunnel oxide after repeated Fowler–Nordheim tunnelling | rising ECC correction rate per TB read; read latency creep |
| **Dust adhesion** | van der Waals forces hold particulate against the fin stack | fan RPM rising for constant temperature and load |

The common shape: **a force operating at nanometre scale, integrated over months, showing
up as a drifting ratio between two things the agent can already measure.** None of these
is visible in an instantaneous reading. All of them are visible in a long enough series.

## Relationship to sensorium

The primitives carry over unchanged, which is the argument that they were the right
primitives:

- **Wakes** — interoception wants a slow cadence. The signal is in months.
- **Watches** — `threshold` on a derived ratio like thermal resistance is exactly the
  shape of "tell me when my body changes."
- **Memory tiers** — this is the use case that justifies them. A fade curve is not
  in the last reading; it is in the fold.
- **Capability requests** — see below.

## What it can't read yet

> **Where this came from:** a Claude session running on an ASUS Zenbook laptop for the
> [animal listener](https://github.com/CollinPadd/animal-listener-log) project. Claude
> checked what it could read about the laptop it was running on. Battery, processor speed,
> memory and disk health all worked, but the processor temperature came back empty.

Many Windows PCs don't let ordinary programs read the processor's temperature, and the
standard Windows tools don't report fan speed. Those are two of the most useful signals
in the tables above.

`vitals.py` doesn't guess or quietly skip them. It lists each missing reading, why it is
missing, and what would provide it:

| Reading | Often available? | If it's missing |
|---|---|---|
| Processor speed and load, free memory, basic disk health | Yes | |
| Battery charge | On laptops | |
| Processor temperature | Often not | Run as administrator, use the chip maker's software, or attach a USB temperature probe |
| SSD wear | Often not | Use `smartctl`, or run as administrator |
| Fan speed | No | Use the PC maker's software or a tool such as LibreHardwareMonitor |

The plan is for the agent to turn that list into requests: tell its owner what it can't
sense and ask for the access or hardware it needs. [sensorium](https://github.com/CollinPadd/sensorium)
is built around the same idea for outside devices. That part isn't written here yet.

## Status

Skeleton. `vitals.py` reads what this machine actually exposes and is honest about what
it cannot. The homeostasis model above is the design; the agent loop is not written, and
should reuse sensorium's rather than fork it.

```sh
python vitals.py            # one reading
python vitals.py --watch 60 # append a sample every 60s to vitals.jsonl
```

---

Built by [Collin Paddock](https://github.com/CollinPadd).
