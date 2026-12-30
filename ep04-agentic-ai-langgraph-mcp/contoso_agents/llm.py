"""Azure OpenAI chat model when configured; otherwise None so the graph runs offline."""
import os


def get_llm():
    if not os.getenv("AZURE_OPENAI_ENDPOINT"):
        return None
    from langchain_openai import AzureChatOpenAI  # pip install langchain-openai

    return AzureChatOpenAI(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        azure_deployment=os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
        api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        temperature=0,
    )
