"""Append-only local workout set log."""
from __future__ import annotations
import argparse
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

class WorkoutLog:
    def __init__(self,path:Path): self.path=path
    def records(self):
        if not self.path.exists(): return []
        rows=[]
        for line_no,line in enumerate(self.path.read_text(encoding="utf-8").splitlines(),1):
            if not line.strip(): continue
            try: row=json.loads(line)
            except json.JSONDecodeError as exc: raise ValueError(f"invalid JSON on line {line_no}") from exc
            if not isinstance(row,dict): raise ValueError(f"record on line {line_no} must be an object")
            rows.append(row)
        return rows
    def add(self,exercise:str,reps:int,weight_kg,session_date:str|None=None,notes:str=""):
        exercise=exercise.strip()
        if not exercise: raise ValueError("exercise must not be empty")
        if reps<1: raise ValueError("reps must be positive")
        try: weight=Decimal(str(weight_kg))
        except (InvalidOperation,ValueError) as exc: raise ValueError("weight must be numeric") from exc
        if not weight.is_finite() or weight<0: raise ValueError("weight must be finite and non-negative")
        day=date.fromisoformat(session_date) if session_date else date.today()
        row={"date":day.isoformat(),"exercise":exercise,"reps":reps,"weight_kg":format(weight,"f"),"notes":notes.strip()}
        self.records()
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.path.open("a",encoding="utf-8",newline="\n") as stream: stream.write(json.dumps(row,ensure_ascii=False)+"\n")
        return row
    def history(self,exercise:str|None=None):
        rows=self.records()
        if exercise is not None: rows=[row for row in rows if row.get("exercise","").casefold()==exercise.strip().casefold()]
        return rows

def main():
    parser=argparse.ArgumentParser(description="Store workout sets in a local JSONL file.")
    parser.add_argument("--db",type=Path,default=Path.home()/".workout-set-log.jsonl")
    sub=parser.add_subparsers(dest="command",required=True)
    add=sub.add_parser("add"); add.add_argument("exercise"); add.add_argument("reps",type=int); add.add_argument("weight_kg"); add.add_argument("--date"); add.add_argument("--notes",default="")
    hist=sub.add_parser("history"); hist.add_argument("--exercise")
    args=parser.parse_args(); log=WorkoutLog(args.db)
    try: result=log.add(args.exercise,args.reps,args.weight_kg,args.date,args.notes) if args.command=="add" else log.history(args.exercise)
    except (OSError,UnicodeError,ValueError) as exc: print(json.dumps({"ok":False,"error":str(exc)},ensure_ascii=False)); return 2
    print(json.dumps({"ok":True,"record":result if isinstance(result,dict) else None,"records":result if isinstance(result,list) else None},ensure_ascii=False,indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())
