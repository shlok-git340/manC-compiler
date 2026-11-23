
class Expression:
    '''base class for all expression nodes'''
    pass

class NumberExpr(Expression):
    '''numerical expressions like 2 or 3.14'''
    def __init__(self, value: Token):
        self.value = value

class BinaryOp(Expression):
    '''binary operations like 1+1'''
    def __init__(self, left: Expression, op: Token, right: Expression):
        self.left = left
        self.op = op
        self.right = right



