from manc.lexer import Token, TokenType, Span
from manc.abstract import Expression, NumberExpr, BinaryOp, IdentifierExpr, CallExpr, IfExpr, Function

#Operator Precedence Table : higher number means higher operator predence
PRECEDENCE_MAP = {
        TokenType.Less : 10,
        TokenType.Greater : 10,
        TokenType.Equal : 10,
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
    def consume_assert(self, expected: TokenType, msg: str) -> Token:
        '''consume a token and assert its expected type'''
        token = self.consume()
        if token._type != expected:
            raise ParseError(f"{msg}. Got {token._type}")
        return token


    def parse(self) -> list[Function]:
        '''top level parser for entire program'''
        functions = []

        while self.current._type != TokenType.Eof:
            #if it is normally a function
            if self.current._type == TokenType.Func:
                func = self.parse_function()
                functions.append(func)
            #if it is a top level expression then create anonymous function
            else:
                expr = self.parse_expression()
                func = Function(expr.span, f"__anon_{len(functions)}", [], expr)
                functions.append(func)
        return functions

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
                span = Span(token.location, token.location)
                return NumberExpr(span, token)

            case TokenType.Identifier:
                token = self.consume()
                ident = IdentifierExpr(Span(token.location, token.location), token)

                #identifier
                if self.current._type != TokenType.LParen:
                    return ident         #normal identifier not function

                #function
                self.consume()           #consume (
                arguments: list[Expression] = []

                while self.current._type != TokenType.RParen and self.current._type != TokenType.Eof:
                    arguments.append(self.parse_expression())
                    if self.current._type == TokenType.Comma:
                        self.consume()
                        
                end_token = self.consume_assert(expected = TokenType.RParen ,msg = "Expected ')' after function arguments")
                return CallExpr(Span(ident.span.start, end_token.location), ident, arguments)

            case TokenType.If:
                start = self.consume().location         #consume if

                condition = self.parse_expression()
                then_expr = self.parse_expression()
                else_expr = None

                if self.current._type == TokenType.Else:
                    self.consume()
                    else_expr = self.parse_expression()
                end = then_expr.span.end if else_expr is None else else_expr.span.end
                return IfExpr(Span(start,end) , condition, then_expr, else_expr)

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
        span = Span(left.span.start, right.span.end)
        return BinaryOp(span, left, op, right)

    def parse_function(self, is_extern: bool = False) -> Function:
        '''parse a function declaration'''
        start = self.consume().location         #func keyword consumed
        name = self.consume_assert(TokenType.Identifier, "expected function name after func")       #name of function
        self.consume_assert(TokenType.LParen, "expected '(' after function declaration")

        parameters: list[Token] = []
        while self.current._type != TokenType.RParen and self.current._type != TokenType.Eof:
            parameters.append(self.consume_assert(TokenType.Identifier, "expected parameter name"))
            if self.current._type == TokenType.Comma:
                self.consume()
        self.consume_assert(TokenType.RParen, "expected ')' after parameters")
        end = self.consume_assert(TokenType.Colon, "expected : after function definition").location

        body = None if is_extern else self.parse_expression()           #body of externally called functions is empty

        return Function(span = Span(start, end if body is None else body.span.end),
                        name = name.value,
                        parameters = parameters,
                        body = body,
                        )











