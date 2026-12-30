class Calculator:
    """A simple calculator class supporting basic arithmetic operations.
    Generated live via nvidia/nemotron-3.5-lightning:free on Kilo AI Gateway (cost: 0).
    """

    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b

    def multiply(self, a, b):
        return a * b

    def divide(self, a, b):
        if b == 0:
            print("Error: Division by zero is not allowed.")
            return None
        return a / b


if __name__ == "__main__":
    calc = Calculator()
    print("add(10, 5):     ", calc.add(10, 5))
    print("subtract(10, 5):", calc.subtract(10, 5))
    print("multiply(10, 5):", calc.multiply(10, 5))
    print("divide(10, 5):  ", calc.divide(10, 5))
    print("divide(10, 0):  ", calc.divide(10, 0))
