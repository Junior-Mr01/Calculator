"""Safe arithmetic-expression backend for Junior.Cal."""

import ast
import operator
import re

MAX_OPERATORS = 50
_ALLOWED_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _evaluate(node):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINARY:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Div) and right == 0:
            raise ValueError("Cannot divide by zero.")
        return _ALLOWED_BINARY[type(node.op)](left, right)
    raise ValueError("Use whole numbers and +, -, ×, ÷ operators only.")


def calculate(expression):
    """Evaluate 2–51 whole numbers with up to 50 arithmetic operators."""
    if not isinstance(expression, str):
        raise ValueError("Enter a calculation.")
    expression = expression.strip()
    if not expression or len(expression) > 350:
        raise ValueError("Enter a calculation of up to 350 characters.")

    tokens = re.findall(r"\d+|[+\-×÷]", expression)
    if "".join(tokens) != re.sub(r"\s+", "", expression):
        raise ValueError("Use whole numbers and +, -, ×, ÷ operators only.")
    numbers = tokens[::2]
    operators = tokens[1::2]
    if len(numbers) < 2 or len(operators) != len(numbers) - 1:
        raise ValueError("Enter at least two whole numbers with an operator between them.")
    if len(operators) > MAX_OPERATORS:
        raise ValueError("A maximum of 50 operators is allowed.")
    if not all(token.isdigit() for token in numbers):
        raise ValueError("Use whole numbers only.")

    python_expression = expression.replace("×", "*").replace("÷", "/")
    try:
        tree = ast.parse(python_expression, mode="eval")
        result = _evaluate(tree)
    except ZeroDivisionError:
        raise ValueError("Cannot divide by zero.")
    except (SyntaxError, OverflowError):
        raise ValueError("Complete the calculation before calculating.")

    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return result
