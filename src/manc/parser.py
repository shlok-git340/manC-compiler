from manc.lexer import Token, TokenType
from manc.abstract import Expression, NumberExpr, BinaryOp

#Operator Precedence Table : higher number means higher operator predence
PRECEDENCE_MAP = {
        TokenType.Plus : 20,
        TokenType.Minus : 20,
        TokenType.Mul : 40,
        TokenType.Div : 40,
        }


class ParserError(Exception):
    pass
class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.cursor = 0

    @property
    def current(self) -> Token:
        '''return the current token'''
        if 0 <= self.cursor < len(self.tokens):
            return self.tokens[self.cursor]
        return self.tokens[-1] #EOF
    def consume(self) -> Token:
        '''consume current token and return it'''
        if 0 <= self.cursor < len(self.tokens):
            token = self.tokens[self.cursor]
        else:
            token = self.tokens[-1]
        self.cursor += 1
        return token

    #entry point, it grows left
    def parse_expression(self) -> Expression:
        '''parse an expression'''
        left = self.parse_primary()

        while PRECEDENCE_MAP.get(self.current._type):
            op = self.consume()
            left = self.parse_binary_op(left, op)
        return left

    def parse_primary(self) -> Expression:
        '''parse a primary expression'''
        match self.current._type:
            case TokenType.LParen:
                self.consume()
                expr = self.parse_expression()
                if self.current._type != TokenType.RParen:
                    raise ParserError(f"Expected ')' but got {self.current._type} ")
                self.consume()
                return expr
            case TokenType.Number:
                token = self.consume()
                return NumberExpr(token)
            case _:
                raise ParserError(f"UnExpected token: {self.current._type} ")

    def parse_binary_op(self, left: Expression, op: Token) -> Expression:
        '''parse a binary operation using Pratt Parsing'''
        current_precedence = PRECEDENCE_MAP.get(op._type, 0)    #predence of current operator
        right = self.parse_primary()                                       #immediate right side
        
        while PRECEDENCE_MAP.get(self.current._type, 0) > current_precedence:#look ahead if the next operator has higher precedence extend right
            next_op = self.consume()
            right = self.parse_binary_op(right, next_op)
        #build the binary operation node
        return BinaryOp(left, op, right)









