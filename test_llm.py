from dotenv import load_dotenv
from text_to_sql.llm.client import LLMClient

load_dotenv()

llm = LLMClient()

response = llm.generate(
    messages=[
        {
            "role": "system",
            "content": "You are an Oracle SQL expert. Return only SQL.",
        },
        {
            "role": "user",
            "content": "Find all people in the PERSON table.",
        },
    ]
)

print(response)