import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def ask_llm(prompt, provider="openai"):
    if not prompt.strip():
        raise ValueError("모델에 보낼 문장을 입력하세요.")

    model = "gpt-4o-mini"
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY를 설정하세요.")

    client = OpenAI(api_key=key, timeout=45, max_retries=0)
    response = client.responses.create(
        model=model,
        input=prompt,
        max_output_tokens=1200,
        store=False,
    )
    if getattr(response, "status", None) == "incomplete":
        raise RuntimeError("모델 응답이 출력 한도에서 중단됐습니다.")

    answer = response.output_text
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("모델의 텍스트 응답이 없습니다.")

    return {"model": model, "answer": answer}
