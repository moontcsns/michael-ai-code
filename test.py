import sys


def get_seat_answer(question: str) -> str | None:
    normalized = question.strip().lstrip("\ufeff").lstrip("ï»¿").lower()
    if normalized == "what seat do you want":
        return "67"
    return None


def main() -> None:
    if sys.stdin.isatty():
        question = input("Ask a question: ")
    else:
        question = sys.stdin.read().strip()

    answer = get_seat_answer(question)
    if answer is not None:
        print(answer)


if __name__ == "__main__":
    main()
