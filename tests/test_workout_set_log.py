import tempfile
import unittest
from pathlib import Path
from workout_set_log import WorkoutLog

class LogTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.log=WorkoutLog(Path(self.tmp.name)/"sets.jsonl")
    def tearDown(self): self.tmp.cleanup()
    def test_add_and_persist(self):
        row=self.log.add("Squat",5,"80.5","2026-01-02","top set")
        self.assertEqual(row["weight_kg"],"80.5"); self.assertEqual(self.log.history(),[row])
    def test_filter_case_insensitive(self):
        self.log.add("Squat",5,80,"2026-01-02"); self.log.add("Bench",8,50,"2026-01-02")
        self.assertEqual(len(self.log.history("sQUAT")),1)
    def test_append_order(self):
        self.log.add("A",1,1,"2026-01-01"); self.log.add("A",2,2,"2026-01-02")
        self.assertEqual([r["reps"] for r in self.log.history()],[1,2])
    def test_reject_blank_exercise(self):
        with self.assertRaises(ValueError): self.log.add(" ",1,1)
    def test_reject_zero_reps(self):
        with self.assertRaises(ValueError): self.log.add("A",0,1)
    def test_reject_negative_weight(self):
        with self.assertRaises(ValueError): self.log.add("A",1,-1)
    def test_reject_nan_weight(self):
        with self.assertRaises(ValueError): self.log.add("A",1,"NaN")
    def test_bad_date_rejected(self):
        with self.assertRaises(ValueError): self.log.add("A",1,1,"yesterday")
    def test_corrupt_log_does_not_append(self):
        self.log.path.write_text("{bad}\n",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"line 1"): self.log.add("A",1,1)
        self.assertEqual(self.log.path.read_text(encoding="utf-8"),"{bad}\n")
    def test_empty_log(self): self.assertEqual(self.log.history(),[])

if __name__=="__main__": unittest.main()
