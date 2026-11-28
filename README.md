# Workout Set Log

Keep a private, append-only workout set history on your computer. Each record stores date, exercise, reps, weight in kilograms, and optional notes. The tool does not give training or health advice and does not upload records.

```powershell
py -3.12 .\workout_set_log.py add "Back Squat" 5 80.5 --date 2026-01-02 --notes "top set"
py -3.12 .\workout_set_log.py history --exercise "Back Squat"
py -3.12 -m unittest discover -s tests -v
```

The default file is `~/.workout-set-log.jsonl`; use `--db` before the command to choose another path. Dates default to today.
