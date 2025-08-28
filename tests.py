from functions.run_python import run_python_file


def test():
    contents = run_python_file("calculator", "main.py")
    print(contents)
    contents = run_python_file("calculator", "main.py", ["3 + 5"])
    print(contents)
    contents = run_python_file("calculator", "test.py")
    print(contents)
    contents = run_python_file("calculator", "../main.py")
    print(contents)
    contents = run_python_file("calculator", "nonexistent.py")
    print(contents)


if __name__ == "__main__":
    test()
