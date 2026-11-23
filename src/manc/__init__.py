from manc.lexer import Lexer
from manc.lexer import Token, TokenType
from manc.abstract import Expression
from manc.parser import Parser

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
    source = "2 + 3 * 4"
    lexer = Lexer(source)
    tokens = lexer.lex()
    parser = Parser(tokens)
    ast = parser.parse_expression()

    print(f"Expression: {source}")
    print(f"Root: {ast.op.value}")
    print(f"  Left: {ast.left.value.value}")
    print(f"  Right: BinaryOp {ast.right.op.value}")
    print(f"    Left: {ast.right.left.value.value}")
    print(f"    Right: {ast.right.right.value.value}")



