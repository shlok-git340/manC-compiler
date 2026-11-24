from manc.lexer import Span

class Expression:
    '''base class for all expression nodes'''
    def __init__(self, span: Span):
        self.span = span

class NumberExpr(Expression):
    '''numerical expressions like 2 or 3.14'''
    def __init__(self, span: Span, value: Token):
        super().__init__(span)
        self.value = value

class BinaryOp(Expression):
    '''binary operations like 1+1'''
    def __init__(self, span: Span, left: Expression, op: Token, right: Expression):
        super().__init__(span)
        self.left = left
        self.op = op
        self.right = right

class IdentifierExpr(Expression):
    '''to handle identifiers'''
    def __init__(self, span: Span, value: Token):
        super().__init__(span)
        self.value = value

class CallExpr(Expression):
    '''function call expressions'''
    def __init__(self, span: Span, callee: IdentifierExpr, arguments: list[Expression]):
        super().__init__(span)
        self.callee = callee
        self.arguments = arguments

class IfExpr(Expression):
    '''if expressions handling'''
    def __init__(self, span: Span, condition: Expression, then_expr: Expression, else_expr: Expression | None):
        super().__init__(span)
        self.condition = condition
        self.then_expr = then_expr
        self.else_expr = else_expr



#new type of AST node for function declarations
class Function:
    def __init__(self, span: Span, name: str, parameters: list[Token], body: Expression | None):
        self.span = span
        self.name = name
        self.parameters = parameters
        self.body = body
