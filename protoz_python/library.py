import os

FILE_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library.txt")


def load_books():
    books = []
    if not os.path.exists(FILE_NAME):
        return books

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line in file:
                parts = line.rstrip("\n").split("|")
                if len(parts) == 6:
                    try:
                        books.append({
                            "id": int(parts[0]), "title": parts[1], "author": parts[2],
                            "year": int(parts[3]), "total": int(parts[4]), "issued": int(parts[5])
                        })
                    except ValueError:
                        print("Пропущена повреждённая строка в файле каталога.")
    except OSError as error:
        print(f"Не удалось прочитать файл: {error}")
    return books


def save_books(books):
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for book in books:
                file.write(f"{book['id']}|{book['title']}|{book['author']}|{book['year']}|{book['total']}|{book['issued']}\n")
        return True
    except OSError as error:
        print(f"Не удалось сохранить файл: {error}")
        return False


def find_book(books, book_id):
    for book in books:
        if book["id"] == book_id:
            return book
    return None


def read_number(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt))
            if value >= minimum:
                return value
            print(f"Введите число не меньше {minimum}.")
        except ValueError:
            print("Нужно ввести целое число.")


def show_books(books):
    if not books:
        print("Каталог пуст.")
        return
    print("\nID | Название | Автор | Год | Всего | Выдано | Свободно")
    for book in books:
        print(f"{book['id']} | {book['title']} | {book['author']} | {book['year']} | "
              f"{book['total']} | {book['issued']} | {book['total'] - book['issued']}")


def add_book(books):
    title = input("Название: ").strip()
    author = input("Автор: ").strip()
    if not title or not author or "|" in title or "|" in author:
        print("Название и автор обязательны; символ | использовать нельзя.")
        return
    year = read_number("Год издания: ", 1)
    total = read_number("Количество экземпляров: ", 1)
    new_id = max([book["id"] for book in books], default=0) + 1
    books.append({"id": new_id, "title": title, "author": author,
                  "year": year, "total": total, "issued": 0})
    if save_books(books):
        print(f"Книга добавлена. ID: {new_id}")


def search_books(books):
    query = input("Фрагмент названия или автора: ").strip().casefold()
    found = [book for book in books if query in book["title"].casefold()
             or query in book["author"].casefold()]
    show_books(found)


def edit_book(books):
    book = find_book(books, read_number("ID книги для изменения: ", 1))
    if book is None:
        print("Книга не найдена.")
        return
    print("Пустое поле оставляет прежнее значение.")
    title = input(f"Название [{book['title']}]: ").strip()
    author = input(f"Автор [{book['author']}]: ").strip()
    year = input(f"Год [{book['year']}]: ").strip()
    total = input(f"Всего экземпляров [{book['total']}]: ").strip()
    try:
        if title:
            if "|" in title:
                raise ValueError
            book["title"] = title
        if author:
            if "|" in author:
                raise ValueError
            book["author"] = author
        if year:
            book["year"] = int(year)
            if book["year"] < 1:
                raise ValueError
        if total:
            book["total"] = int(total)
            if book["total"] < max(1, book["issued"]):
                print("Всего не может быть меньше выданного количества.")
                return
    except ValueError:
        print("Проверьте введённые данные.")
        return
    if save_books(books):
        print("Книга изменена.")


def delete_book(books):
    book = find_book(books, read_number("ID книги для удаления: ", 1))
    if book is None:
        print("Книга не найдена.")
    elif book["issued"]:
        print("Сначала примите возврат всех выданных экземпляров.")
    else:
        books.remove(book)
        if save_books(books):
            print("Книга удалена.")


def issue_books(books):
    book = find_book(books, read_number("ID книги для выдачи: ", 1))
    if book is None:
        print("Книга не найдена.")
        return
    count = read_number("Количество экземпляров: ", 1)
    if count > book["total"] - book["issued"]:
        print(f"Свободно только {book['total'] - book['issued']} экземпляров.")
        return
    book["issued"] += count
    if save_books(books):
        print("Выдача записана.")


def return_books(books):
    book = find_book(books, read_number("ID книги для возврата: ", 1))
    if book is None:
        print("Книга не найдена.")
        return
    if book["issued"] == 0:
        print("Нет выданных экземпляров.")
        return
    count = read_number("Количество возвращаемых экземпляров: ", 1)
    if count > book["issued"]:
        print(f"Выдано только {book['issued']} экземпляров.")
        return
    book["issued"] -= count
    if save_books(books):
        print("Возврат записан.")


def show_statistics(books):
    total = sum(book["total"] for book in books)
    issued = sum(book["issued"] for book in books)
    print(f"Наименований: {len(books)}")
    print(f"Всего экземпляров: {total}")
    print(f"Выдано: {issued}")
    print(f"Свободно: {total - issued}")


def main():
    books = load_books()
    print(f"Загружено книг: {len(books)}")
    while True:
        print("\n1. Показать все книги\n2. Добавить книгу\n3. Найти книгу")
        print("4. Изменить книгу\n5. Удалить книгу\n6. Выдать экземпляры")
        print("7. Принять возврат\n8. Статистика\n0. Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            show_books(books)
        elif choice == "2":
            add_book(books)
        elif choice == "3":
            search_books(books)
        elif choice == "4":
            edit_book(books)
        elif choice == "5":
            delete_book(books)
        elif choice == "6":
            issue_books(books)
        elif choice == "7":
            return_books(books)
        elif choice == "8":
            show_statistics(books)
        elif choice == "0":
            save_books(books)
            print("Каталог сохранён. До свидания!")
            break
        else:
            print("Нет такого пункта меню.")


if __name__ == "__main__":
    main()
