class ModuleWarning:
    description: str = ""
    location: tuple[int, int] = [-1, -1]


if __name__ == "__main__":
    w = ModuleWarning()
    print(w.description)
    print(w.location)
