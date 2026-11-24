#to convert the source code into stream of tokens

from enum import Enum, auto
from dataclasses import dataclass

class TokenType(Enum):
    #Literals
    Number = auto()
    Identifier = auto()
    #Keywords
    If = auto()
    Else = auto()
    Func = auto()
    Extern = auto()
    #Operators
    Plus = auto()
    Minus = auto()
    Mul = auto()
    Div = auto()
    #Comparison
    Greater = auto()
    Less = auto()
    Equal = auto()
    #Delimiters
    LParen = auto()
    RParen = auto()
    Comma = auto()
    Colon = auto()
    #EOF
    Eof = auto()

@dataclass
class Location:
    row: int
    column: int

@dataclass
class Span:
    start: Location
    end: Location

@dataclass
class Token:
    location: Location
    _type: TokenType
    value: str

KEYWORDS = {
        "func" : TokenType.Func,
        "if" : TokenType.If,
        "else" : TokenType.Else,
        "extern" : TokenType.Extern,
        }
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

    def peek(self, offset: int = 1) -> str:
        '''peeks the next char without consuming it'''
        pos = self.cursor + offset
        if pos < len(self.source):
            return self.source[pos]
        return '\0'

    def lex(self) -> list[Token]:
        while self.current != "\0":
            #skip blank spaces
            if self.current.isspace():
                self.increment()
                continue
            #for comments
            if self.current == '#':
                while self.current != '\n'and self.current != '\0':
                    self.increment()
                continue
            #for numbers
            if self.current.isdigit():
                start = self.cursor
                while self.current.isdigit():
                    self.increment()
                self.push_token(TokenType.Number, self.source[start:self.cursor])
                continue
            #for identifiers and Keywords
            if self.current.isalpha() or self.current == '_':
                start = self.cursor
                while self.current.isalnum() or self.current == '_':
                    self.increment()
                word = self.source[start:self.cursor]
                token_type = KEYWORDS.get(word, TokenType.Identifier)
                self.push_token(token_type, word)
                continue
            #for equal to comparison ==
            if self.current == '=' and self.peek() == '=':
                self.push_token(TokenType.Equal, "==")
                self.increment()
                self.increment()
                continue
            #for other characters
            single_char_tokens = {
                 '(': TokenType.LParen,
                 ')': TokenType.RParen,
                 ',': TokenType.Comma,
                 ':': TokenType.Colon,
                 '+': TokenType.Plus,
                 '-': TokenType.Minus,
                 '*': TokenType.Mul,
                 '/': TokenType.Div,
                 '>': TokenType.Greater,
                 '<': TokenType.Less,
            }
            if token_type := single_char_tokens.get(self.current):
                self.push_token(token_type, self.current)
                self.increment()
                continue

            #any other illegal token
            raise Exception(f"Unexpected character: {self.current} at row: {self.row} and column: {self.column}")
        #at last add EOF character to list
        self.tokens.append(Token(Location(self.row, self.column), TokenType.Eof, ""))
        return self.tokens




