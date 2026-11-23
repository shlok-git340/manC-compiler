#to convert the source code into stream of tokens

from enum import Enum, auto
from dataclasses import dataclass

class TokenType(Enum):
    Number = auto()
    Plus = auto()
    Minus = auto()
    Mul = auto()
    Div = auto()
    LParen = auto()
    RParen = auto()
    Eof = auto()

@dataclass
class Location:
    row: int
    column: int

@dataclass
class Token:
    location: Location
    _type: TokenType
    value: str

class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.tokens: list[Tokens] = []
        self.cursor = 0
        self.row = 0
        self.column = 0

    @property
    def current(self) -> str:
        '''returns the current character from the source'''
        if 0 <= self.cursor < len(self.source):
            return self.source[self.cursor]
        return "\0"

    def increment(self):
        '''moves to next character'''
        if self.current == "\n":
            self.row += 1
            self.column = 0
        else:
            self.column += 1
        self.cursor += 1

    def push_token(self, token_type: TokenType, value: str):
        '''adds the token to list of tokens'''
        token = Token(
                    Location(self.row, self.column - len(value) + 1),
                    token_type,
                    value
                )
        self.tokens.append(token)

    def lex(self) -> list[Token]:
        while self.current != "\0":
            #skip blank spaces
            if self.current.isspace():
                self.increment()
                continue
            #for numbers
            if self.current.isdigit():
                start = self.cursor
                while self.current.isdigit():
                    self.increment()
                self.push_token(TokenType.Number, self.source[start:self.cursor])
                continue
            #for other characters
            single_char_tokens = {
                '(': TokenType.LParen,
                 ')': TokenType.RParen,
                '+': TokenType.Plus,
                 '-': TokenType.Minus,
                 '*': TokenType.Mul,
                 '/': TokenType.Div,
            }
            if token_type := single_char_tokens.get(self.current):
                self.push_token(token_type, self.current)
                self.increment()
                continue
            raise Exception(f"Unexpected character: {self.current} at row: {self.row} and column: {self.column}")
        self.tokens.append(Token(Location(self.row, self.column), TokenType.Eof, ""))
        return self.tokens




