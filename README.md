# sim-pulseox

Training fingertip pulse oximeter for rescuer and medic drills. It measures nothing: an instructor sets SpO2, pulse rate and the pleth waveform over the air, and the device shows them like a real oximeter.

- `hardware/`: enclosure model, layout, pin map, BOM, assembly notes.
- `firmware/`: code later; [screen mock-ups](firmware/mockups/screen_mockup.py) and the [scenario design](firmware/SCENARIOS.md) (the device changes its readings over time on its own).
- [`NOTES.md`](NOTES.md): conventions, decisions, verified facts, open questions, how to search prices and models.
- `tools/`: search scripts for aliexpress.ru, Printables and MakerWorld.
