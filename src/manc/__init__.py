from manc.lexer import *
from manc.parser import *
from manc.abstract import *

def print_expr(expr: Expression, indent: int = 0) -> None:
    """Recursively print the AST structure."""
    prefix = "  " * indent

    if isinstance(expr, NumberExpr):
        print(f"{prefix}NumberExpr({expr.value.value})")

    elif isinstance(expr, IdentifierExpr):
        print(f"{prefix}IdentifierExpr({expr.value.value})")

    elif isinstance(expr, BinaryOp):
        print(f"{prefix}BinaryOp({expr.op.value})")
        print(f"{prefix}  left:")
        print_expr(expr.left, indent + 2)
        print(f"{prefix}  right:")
        print_expr(expr.right, indent + 2)

    elif isinstance(expr, CallExpr):
        print(f"{prefix}CallExpr")
        print(f"{prefix}  callee: {expr.callee.value.value}")
        print(f"{prefix}  args:")
        for arg in expr.arguments:
            print_expr(arg, indent + 2)

    elif isinstance(expr, IfExpr):
        print(f"{prefix}IfExpr")
        print(f"{prefix}  condition:")
        print_expr(expr.condition, indent + 2)
        print(f"{prefix}  then:")
        print_expr(expr.then_expr, indent + 2)
        if expr.else_expr:
            print(f"{prefix}  else:")
            print_expr(expr.else_expr, indent + 2)

def main() -> None:
    # source = "(2 + 3) * 4"
    # lexer = Lexer(source)
    # tokens = lexer.lex()
    # print(tokens)
    # for token in tokens:
    #     print(f"{token._type.name} : {token.value}")
    
    #AST for 2 + (3 * 4)
    # ast = BinOp(
    #         left = NumberExpr(Token(TokenType.Number, "2")),
    #         op = Token(TokenType.Plus, "+"),
    #         right = BinOp(
    #                     left = NumberExpr(Token(TokenType.Number, "3")),
    #                     op = Token(TokenType.Mul, "*"),               
    #                     right = NumberExpr(Token(TokenType.Number, "4"))
    #             )
    #         )

    # Test operator precedence: 2 + 3 * 4
    # source = "2 + 3 * 4"
    # lexer = Lexer(source)
    # tokens = lexer.lex()
    # parser = Parser(tokens)
    # ast = parser.parse_expression()
    # print(f"Expression: {source}")
    # print(f"Root: {ast.op.value}")
    # print(f"  Left: {ast.left.value.value}")
    # print(f"  Right: BinaryOp {ast.right.op.value}")
    # print(f"    Left: {ast.right.left.value.value}")
    # print(f"    Right: {ast.right.right.value.value}")


    # Test identifier parsing
    # source = "x + y"
    # lexer = Lexer(source)
    # tokens = lexer.lex()
    # parser = Parser(tokens)
    # ast = parser.parse_expression()
    # print(f"Root: {ast.op.value}")
    # print(f"  Left: {ast.left.value.value}")   # "x"
    # print(f"  Right: {ast.right.value.value}")  # "y"

    # source = "factorial(5,6,7)"
    # lexer = Lexer(source)
    # tokens = lexer.lex()
    # print(tokens)
    # parser = Parser(tokens)
    # ast = parser.parse_expression()
    # print(ast)
    #
    # print(f"Function: {ast.callee.value.value}")
    # print(f"Arguments: {len(ast.arguments)}")
    # print(f"Arg 0: {ast.arguments[0].value.value}")
    #
    # source = """if n < 2
    #             1 
    #           else
    #             n * 2"""
    # lexer = Lexer(source)
    # tokens = lexer.lex()
    # parser = Parser(tokens)
    # ast = parser.parse_expression()
    #
    # print(f"Type: {type(ast).__name__}")
    # print(f"Condition: {ast.condition.op.value}")  # <
    # print(f"Then: {ast.then_expr.value.value}")    # 1
    # print(f"Else: {ast.else_expr.op.value}")       # *


    source = """
    # Test the full parser
    func factorial(n) :
        if n < 2
            1
        else
            n * factorial(n - 1)

    func fib(n) :
        if n < 2
            n
        else
            fib(n - 1) + fib(n - 2)

    # Top-level expression
    extern func putchard(71)
    factorial(5)
    """

    lexer = Lexer(source)
    tokens = lexer.lex()
    parser = Parser(tokens)
    functions = parser.parse()

    print("\nParsed functions:")
    for func in functions:
        print(f"\nFunction: {func.name}")
        print(f"  Parameters: {[p.value for p in func.parameters]}")
        if func.body:
            print(f"  Body:")
            print_expr(func.body, indent=2)
