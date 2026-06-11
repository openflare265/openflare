# OpenFlare FLAPT Package: book-reader

name = "book-reader"
version = "1.0.0"


def load_book():
    print("\n=== BOOK READER ===")
    print("Enter your book text (type END to finish)\n")

    lines = []

    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)

    return "\n".join(lines)


def read_book(book_text):
    print("\n📖 READING BOOK:\n")
    print("-" * 40)
    print(book_text)
    print("-" * 40)
    print("\nEND OF BOOK\n")


def run():
    book = load_book()
    read_book(book)