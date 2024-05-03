class ModuleWarning:
    description: str = ""


if __name__ == "__main__":
    w = ModuleWarning()
    print(w.description)
    print(w.location)
