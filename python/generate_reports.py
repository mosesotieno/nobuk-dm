from pathlib import Path
import pandas as pd

from report_generator import build_member_report

INPUT_FILE = "contributions.csv"
OUTPUT_DIR = "reports"


def safe_filename(text):

    result = []

    for c in text:

        if c.isalnum():
            result.append(c)

        elif c in (" ", "-", "_"):
            result.append("_")

    return "".join(result)


def main():

    Path(OUTPUT_DIR).mkdir(exist_ok=True)

    print("Loading data...")

    df = pd.read_csv(INPUT_FILE)

    df["amount"] = (
        pd.to_numeric(
            df["amount"],
            errors="coerce"
        )
        .fillna(0)
    )

    generated = 0

    for member_name, member_df in (
            df.groupby("member_name")):

        outfile = (
            Path(OUTPUT_DIR)
            / f"{safe_filename(member_name)}.pdf"
        )

        print(f"Generating {outfile.name}")

        build_member_report(
            member_name=member_name,
            contributions_df=member_df.copy(),
            output_file=str(outfile)
        )

        generated += 1

    print()
    print(f"{generated} reports generated")


if __name__ == "__main__":
    main()