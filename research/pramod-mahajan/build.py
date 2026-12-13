"""Rebuild the standalone profile, or validate the notes with --check."""

import argparse
import sys
from importlib import import_module
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
shared = import_module("1950s.build")
OUTPUT = HERE.parents[1] / "Pramod_Mahajan_Political_Research.xlsx"


def read_profile():
    data, retrievals = shared.parse_notes(HERE / "pramod-mahajan.txt")
    tables = data["tables"]
    context = tables["Context & Constraints"]["rows"]
    assert len(data["phases"]) == 4 and len(context) == 50
    assert {s["Source ID"] for s in data["sources"]} == {
        sid for c in data["claims"] for sid in c["candidate_source_ids"]
    }

    # Direct contests use valid votes. Rajya Sabha vote values belong in the narrative.
    results = tables["Elections"]["rows"]
    direct = [r for r in results if r["House / route"] == "Lok Sabha / direct"]
    indirect = [r for r in results if r["House / route"] == "Rajya Sabha / indirect"]
    assert len(results) == 7 and [r["Year"] for r in indirect] == [1986, 1992, 1998, 2004]
    assert all(r["Candidate votes"] is None and r["Vote share"] is None for r in indirect)
    # Election Commission returns S31–32 and S35–37.
    returns = {1984: (642516, -96274), 1996: (914917, 191563), 1998: (1029784, -47452)}
    assert [r["Year"] for r in direct] == list(returns)
    for row in direct:
        valid, margin = returns[row["Year"]]
        votes = row["Candidate votes"]
        assert votes - row["Opponent votes"] == margin
        assert row["Result"] == ("Won" if margin > 0 else "Lost")
        assert abs(round(100 * votes / valid, 2) - 100 * row["Vote share"]) < 1e-8

    # Link selected records to the relevant period, gender and evidence discussions.
    links = {
        "V02": "X110", "V03": "X107 G01", "V04": "X110", "V05": "X201 X209",
        "V06": "X103 X203 X303 X402", "V07": "X208", "V08": "X302",
        "V09": "X304 X310", "V10": "X308 G07", "V11": "X406 X403",
        "V12": "X410", "V13": "X408 G03 G10",
        "O06": "X210", "O13": "X310", "O16": "X407 G08",
        "P01": "X306", "P02": "X306", "P07": "X308 G07 G09", "P08": "X305",
        "I01": "X106", "I02": "X206", "I03": "X201 X209", "I04": "X206",
        "I07": "X307 G04", "I08": "X404", "I09": "X406",
        "C01": "X208 X410", "C05": "X404", "C06": "X404 X403",
        "C08": "G06 X410", "C09": "X410", "C12": "X410",
        "L01": "X308 G07", "L02": "X304 X310", "L03": "G03 G10",
        "L04": "X403 X401", "L05": "X406",
    }
    for row in direct:
        phase = data["phases"].index(row["Career phase"]) + 1
        row["Context IDs"] = f"X{phase}03"
    for table in tables.values():
        for row in table["rows"]:
            if row.get("ID") in links:
                row["Context IDs"] = "; ".join(links[row["ID"]].split())
    shared.rw.validate_data(data, retrievals)
    return data, retrievals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate without writing files")
    args = parser.parse_args()
    data, retrievals = read_profile()
    print(data["subject"], len(data["claims"]), "claims,", len(data["sources"]), "sources")
    if args.check:
        return
    shared.dump(HERE / "research.json", data)
    shared.dump(HERE / "retrievals.json", retrievals)
    validation = HERE / "validation.json"
    report = shared.rw.build(data, retrievals, OUTPUT, validation)
    report = shared.style_workbook(
        OUTPUT, report, HERE.name, data, profile_label="MAHARASHTRA   •   NATIONAL POLITICS"
    )
    report["file"] = OUTPUT.name
    shared.dump(validation, report)
    print(OUTPUT.name, report["evidence"]["status_counts"], len(report["formula_checks"]), "formulas")


if __name__ == "__main__":
    main()
