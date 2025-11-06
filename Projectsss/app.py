

import argparse
import json
import os
from pathlib import Path
import pandas as pd



from ocr_utils import extract_text_from_image
from matcher import match_medicines, load_medicine_db

def parse_args():
    p = argparse.ArgumentParser(description="Prescription -> Structured medicines")
    p.add_argument("--image", "-i", required=True, help="Path to prescription image")
    p.add_argument("--db", "-d", default="medicines.csv", help="Medicines CSV database")
    p.add_argument("--output", "-o", default=None, help="Output CSV/JSON file (ext .csv or .json)")
    p.add_argument("--top", type=int, default=3, help="How many top fuzzy matches to show per detected token")
    p.add_argument("--min-score", type=int, default=65, help="Minimum fuzzy score to accept match (0-100)")
    return p.parse_args()

def extract_possible_medicine_tokens(text):
    """
    Heuristic: split lines, keep tokens that look like medicine lines:
    - contain alphabets and maybe digits and mg/mL/OD/BD etc
    - return list of candidate strings
    """
    tokens = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for ln in lines:
        # common words to ignore (doctor notes)
        ignore_starts = ("take", "tab", "tabs", "tablet", "capsule", "apply", "after", "before", "if", "then", "advise")
        if any(ln.lower().startswith(x) for x in ignore_starts):
            continue
        # if line has alphabets and not completely numeric
        if any(c.isalpha() for c in ln) and not ln.isdigit():
            tokens.append(ln)
    return tokens

def extract_dosage_from_line(line):
    
    import re
    dosage_patterns = [
        r"\b\d+\.?\d*\s?mg\b",
        r"\b\d+\.?\d*\s?g\b",
        r"\b\d+\.?\d*\s?ml\b",
        r"\bOD\b", r"\bBD\b", r"\bTID\b", r"\bSOS\b", r"\bHS\b", r"\bstat\b"
    ]
    found = []
    for pat in dosage_patterns:
        for m in re.finditer(pat, line, flags=re.IGNORECASE):
            found.append(m.group(0))
    return ", ".join(found) if found else ""

def main():
    args = parse_args()
    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Error: image not found: {image_path}")
        return

    # load medicines database
    meds_df = load_medicine_db(args.db)

    # OCR
    print("Running OCR ...")
    text = extract_text_from_image(str(image_path))
    print("---- OCR TEXT START ----")
    print(text)
    print("---- OCR TEXT END ----\n")

    # heuristics: get candidate lines
    candidates = extract_possible_medicine_tokens(text)
    if not candidates:
        print("No candidate medicine lines detected. Try a clearer image or a bigger medicines DB.")
    else:
        print(f"Detected {len(candidates)} candidate lines.")

    results = []
    for line in candidates:
        dosage = extract_dosage_from_line(line)
        matches = match_medicines(line, meds_df, top_n=args.top)
        # filter by min score
        good_matches = [m for m in matches if m["score"] >= args.min_score]
        # if nothing passes threshold, still keep top 1 (for user review)
        if not good_matches and matches:
            good_matches = [matches[0]]
        results.append({
            "line": line,
            "dosage_detected": dosage,
            "matches": good_matches
        })

    # flatten to dataframe for output (one row per top match)
    rows = []
    for r in results:
        if r["matches"]:
            for m in r["matches"]:
                rows.append({
                    "original_line": r["line"],
                    "dosage_detected": r["dosage_detected"],
                    "match_name": m["name"],
                    "match_score": m["score"],
                    "match_medicine_id": m.get("id", "")
                })
        else:
            rows.append({
                "original_line": r["line"],
                "dosage_detected": r["dosage_detected"],
                "match_name": "",
                "match_score": 0,
                "match_medicine_id": ""
            })

    df = pd.DataFrame(rows)

    if args.output:
        out = Path(args.output)
        if out.suffix.lower() == ".csv":
            df.to_csv(out, index=False)
            print(f"Saved CSV -> {out}")
        elif out.suffix.lower() == ".json":
            df.to_json(out, orient="records", indent=2)
            print(f"Saved JSON -> {out}")
        else:
            # default to csv
            out_csv = out.with_suffix(".csv")
            df.to_csv(out_csv, index=False)
            print(f"Saved CSV -> {out_csv}")
    else:
        print("\n--- Results ---")
        print(df.to_string(index=False))

if __name__ == "__main__":
    main()
