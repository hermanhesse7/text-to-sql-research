
from pathlib import Path
from datetime import datetime, timezone

from text_to_sql.pipeline import TextToSQLPipeline


QUESTIONS = [
    "List the first and last names of all people in the database.",

    "Find the first and last names and nationalities of people born after January 1, 1990.",

    "List each person's first name, last name, educational institution, and field of study.",

    "Find the first and last names of people, their employers, and their job titles.",

    "List the first and last names of people and the hobbies they are interested in.",

    "Find the first and last names of all people along with their contact information.",

    "List each person's first name, last name, city, and country based on their addresses.",

    "Find the first and last names of people who have travelled to Italy.",

    "Find the first and last names of people who have participated in social events.",

    "Find the first and last names of people who have more than one education record.",
]


def main() -> None:
    pipeline = TextToSQLPipeline()

    output_path = Path("data/generated_sql_examples.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Text-to-SQL Generated Examples",
        "",
        f"Generated at: {datetime.now(timezone.utc).isoformat()}",
        "",
        "Model: Qwen2.5-Coder-7B-Instruct",
        "",
        "Each SQL query was generated using the TextToSQLPipeline "
        "and passed through SQL validation.",
        "",
        "---",
        "",
    ]

    successful = 0

    for index, question in enumerate(QUESTIONS, start=1):
        print(f"[{index}/{len(QUESTIONS)}] Generating SQL...")

        lines.extend([
            f"## Example {index}",
            "",
            "**Natural-language description:**",
            "",
            question,
            "",
        ])

        try:
            sql = pipeline.generate_sql(question)

            lines.extend([
                "**Generated SQL:**",
                "",
                "```sql",
                sql.strip(),
                "```",
                "",
                "**Status:** Successfully generated and validated.",
                "",
            ])

            successful += 1
            print(f"[{index}/{len(QUESTIONS)}] Success")

        except Exception as exc:
            lines.extend([
                "**Generation error:**",
                "",
                f"`{type(exc).__name__}: {exc}`",
                "",
            ])

            print(f"[{index}/{len(QUESTIONS)}] Failed: {exc}")

        lines.extend(["---", ""])

    lines.extend([
        "## Summary",
        "",
        f"- Total questions: {len(QUESTIONS)}",
        f"- Successfully generated and validated: {successful}",
        f"- Failed: {len(QUESTIONS) - successful}",
        "",
    ])

    output_path.write_text("\n".join(lines), encoding="utf-8")

    print("\nGeneration completed.")
    print(f"Successful: {successful}/{len(QUESTIONS)}")
    print(f"Output file: {output_path}")


if __name__ == "__main__":
    main()
