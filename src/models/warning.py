class Warning:
    description: str = ""
    location: tuple[int, int] = [-1, -1]


if __name__ == "__main__":
    w = Warning()
    print(w.description)
    print(w.location)
