from src.api.llm_api import ask_llm
from src.db.aichat import create_chat


def main():
    user_id = "jmlee"
    print("대화를 시작합니다. 종료하려면 'q' 또는 'exit'를 입력하세요.\n")

    while True:
        try:
            user_input = input("Input: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n대화를 종료합니다.")
            break

        if not user_input:
            continue

        if user_input.lower() in ("q", "exit"):
            print("대화를 종료합니다.")
            break

        try:
            result = ask_llm(user_input, provider="openai")
            answer = result["answer"]
            model = result["model"]
            print(f"\n[{model}]\n{answer}\n")
            create_chat(
                user_id=user_id, question=user_input, answer=answer, model=model
            )
        except Exception as e:
            print(f"[오류] {e}\n")


if __name__ == "__main__":
    main()
