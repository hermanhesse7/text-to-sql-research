
from dotenv import load_dotenv

from text_to_sql.pipeline import TextToSQLPipeline
from text_to_sql.validation.sql_validator import SQLValidationError


def main() -> None:
    load_dotenv()

    pipeline = TextToSQLPipeline()

    question = "Find the first and last names of people who have travelled to Italy."

    print("\nNATURAL LANGUAGE QUESTION")
    print(question)

    try:
        generated_sql = pipeline.generate_sql(question)

        print("\nGENERATED AND VALIDATED SQL")
        print(generated_sql)

        print("\nPipeline completed successfully!")

    except SQLValidationError as exc:
        print(f"\nSQL validation failed: {exc}")

    except Exception as exc:
        print(f"\nPipeline failed: {exc}")
        raise


if __name__ == "__main__":
    main()
