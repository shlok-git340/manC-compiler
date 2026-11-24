so I am building this compiler in phases and this is the file in which I store all my technical decisions for later reference

first phase of compiler is Lexer
initially, it converts the source code, stream of all random characters, into stream of meaningful tokens
TOKEN consists of two things, lexeme and token
lexeme is the type of token, i.e. number , paranthesis, operator
token is the value of token i.e. 2, ( , +

I created lexer.py for all lexer logic
it contains TokenType as enum with different types initailised with auto()
and it contains dataclass Token which is the actual token with its type and value

then we create Lexer class to contain the state of source code and apply methods to manipulate it 
In constructor we initialise the source code, the tokens list to store result and cursor to know where we currently are in source

then we create some utility methods for cleaner and reusable code
current: (with property decorator so we can use attributes on it like isspace) : to know what is the current character
increment: to move forward one character
push_token: to add the character with its type in the token list to be returned

then lex is the method which actually performs lexing
lex logic: iterate through the source by incrementing and continuing the loop until we reach a sentinal end of file character '\0'
skip blank spaces by checking current.isspace
then check for either number or other character
if number then mark the start of the number and keep checking until it is not a number anymore and thus we get the full multi-digit number and add it to list
if other character then check its type and add it to list (walrus operator doesn't give error if result is None it simply uses it as None)
at last raise Exception if an unexpected character occurs
and after loop ends , add End of File character at last of list
and return the list of tokens to be parsed in next phase

later also added Location support for each character so that debugging is easier, a compiler must tell exactly which line gave the error
we created Location class with row and column, added location value in Token class
initialised row and col to 0 in constructor, and increment method checks the location, if it is end of line '\n' then row +1 col = 0
if not then simply col +1



then we create the abstract.py and create the basic structure of the ABstract syntax tree
we use trees to represent the language because strings do not show the structural and heirarchial meaning
they cannot represent precedence order
it is called abstract because iit strips away the noise like parentheses and semicolons and whitespaces and only takes the meaningful parts 
parse trees use the semincolons and all and are mostly used in formatter tools
in trees, deeper nodes are evaluated first

we will walk the tree nodes for error informations
Different Parsing techniques :
yacc like parser generators
Recursive decent parser
Pratt parsing
parser combinator

I will be using recursive decent in general becuase i want to understand real world applications on recursion
and I will be using pratt parsing to handle operator precendence since it is considered best for this usecase

AST Design:
Expression base class
two subclasses : NumberExpr for number expresssion like 2 or 3.14 and it takes whole Token object as value
                 BinOp for Binary Operations like 2 + 1 , takes left and right expressions and the middle operator


next phase is Parser

further we create a parser.py file which will contain our parser class and its method
with a similar approach we create a parser class for state management, the constuctor initialises the object with the source as tokens list and and a cursor, we just gotta see the list of tokens generated from lexing and where we currently are in that list
(also created a parse error class which inherits from exception class for raising parser related custom errors)

and then with similar logic as lexer, we create two new helper methods in this class
current only returns the current token from the list and EOF token at last
consume returns the current token and also moves forward the cursor

then we create the three core parsing algorithms for now
we are following recursive decent parsing which creates a method for each grammer rule, for now I'll try to parse a simple expression like 2 + 3 * 4
these are called primary expressions
and we will use the binding power logic from predence climbing or pratt parsing for handling operator precedence so we create an operator precedence table the precedence map dictionary and alot each operator a number, plus and minus = 20, mul and div = 40
higher number means higher precedence priority
and the expression with higher priority must come on a deeper level of AST so that is it processed first , which can be achieved through recursion
we used numbers like 20 and 40 instead of 1,2,3 so that we we extend the language to more operators they can fit in between these without renumbering the whole thing like if operator has prededence between plus and mul it can go 30

then the three core parsing algorithms which implement the actual parsing

the working trace of 1 + 2 * 3
tokens = [Num(1), Plus(+), Num(2), Mul(*), Num(3), EOF]
cursor  = 0
parse_expression the entry point is called
left = self.parse_primary is called
current = Num(1) , cursor = 1, returned NumberExpr(Num(1))
left = NumberExpr(Num(1))
current = Plus(+)
it is in precedence map so enter the while loop
    op = Plus(+) , cursor = 2
    left = parse_binary_op(left = NumberExpr(Num(1)), op = Plus(+))

enter the parse_binary_op method
current_precedence = precedence of op = precedence of Plus(+) = 20
right = NumberExpr(Num(2)) since cursor = 2
cursor = 3
now precedence of current(Mul(*)) = 40 > 20
enter while loop 
    next_op = Mul(*) , cursor = 4
    right = parse_binary_op(left = NumberExpr(Number(2)), op = Mul(*))
                current_precedence = 40
                right = Num(3) , cursor = 5
                current = EOF with precedence = 0
                so does not enter while loop
                Returns BinaryOp(NumberExpr(Number(2)), Mul(*), NumberExpr(Number(3)))
    right = BinaryOp(NumberExpr(Number(2)), Mul(*), NumberExpr(Number(3)))
    loop checks again for current._type's precedence ,since it is EOF so 0 so loop ends
    Returns BinaryOp(NumberExpr(Num(1), Plus(+), BinaryOp(NumberExpr(Num(2)), Mul(*), NumberExpr(Num(3))))

final tree becomes: Plus(+)
                    /   \
                Num(1)  Mul(*)
                        / \
                    Num(2) Num(3)
without even the use of parenthesis , by bodmas rule multiplication is given more priority in tree

so what does each method do
parse_primary has only one job , to extract atomic element and move the cursor forward
if it is a number then wrap it in NumberExpr node and consume
if it is a parenthesised expression then consume to move forward the '(', then use parse expression to recursively solve inside of it and expect an ')'
it mathes the current's type and anything else raises error

parse_expression is the entry point 
its job is to call other parse methods
it initialises left to be first token using parse_primary, then starts a while loop until there are operators in the source
it consumes the operator and calls parse_binary_op with left and op

parse_binary_op is the core algorithm of pratt parsing 
it notes the precedence of current operator and immediate right value to it
then it starts a while loop checking the value of current precedence against of further operators
till further ones are greater than current the right keeps getting extended
by recursively calling itself
and when EOF is reached , precedence is 0
loop breaks and returns BinaryOp(left, op, right) node

these three just keep passing the controller to each other and build an AST

at this point a simple calculator parser is ready


now we add three more things to make this a parser of an actual language: functions , conditionals, loops

to add support for identifiers , i.e. names for parts of program, like fact, x , func etc
we add a new token type called Identifier
then in main lexer loop we add  support for identifier smilar to numbers
but Identifiers can only start from underscore or letter not number, so x1 is allowed 1x is not
so if it starts from alphabet or underscore then mark the start and keep incrememnting till we see alphanumeric or underscore
then final word is the start to current cursor position
and we simply push it into token list with identifier type

for parsing identifiers , similar to numbers , add a new node in AST named IdentifierExpr which takes token as value and added a new case in parse_primary match, for tokentype Identifier and it simply consumes the token, wraps it in Identifier node and return it

now keywords are same as identifiers they are also names but they are just reserved fr a special usecase in language
so we add a KEYWORDS table at the top of lexer and before pushing identifier into token list we first check if it is a keyword or not and if it is then we push it with the keyword's own tokentype, we added func, if, else, extern keywords and created their token types too

also added some more operators like colon, comma, less, greater and equal to both token type and single_char_tokens for lexing 
most of them were handled similar to multiply, add , divide
comparison equal (==) was tricky
if we encounter single equal and we process it then it won't be present in any operator table
so for = we need to check one character further to see if it is starting of a comparison equal
we add a new helper method called peek which checks a token further at a given offset without consuming it
then whenever we encounter = we check if self.peek() == '=' and then lex it as TokenType.Equal
we place this check before single character tokens so that longest sequence first works properly otherwise it'll check a single = first and fail

for the new less, greater and equal operators, we add value as 10 to precedence map in parser since they have lesser priority than add sub, mul, div

and then finally we add support for comments, at top of lexer, after removing blank spaces, any line starting with '#', we increment until we encounter a new line \n char and EOF and skip the comments as a whole
they do not reach the parser since they provide no meaning to code  


now for functions, functions are just another idetifier except they have a ( immediately after the name
so for working with function calls first
function call is like : add(a, b) in our language
it has two parts, callee and arguments
so we create a new CallExpr node in AST where callee is IdentifierExpr and arguments is list of Expressions(can be anything)

then in the identifier case of parser_primary, we add a check, we create identifier node, but then check the next token, if it is not '(' then it is simply an identifier we can return it but if it has, then it is a function call, and then we consume the ( and create list of arguments and check for them until we reach EOF or )
append those arguments by parse_expression into list and consume when encounter commas

also we create a new helper function consume_assert which consumes a token and checks whether it is of given TokenType or not because it was a repetetive task and to be used everywhere further so DRY principle 

for conditionals:
now for if-then-else
in usual languages like C, if are statements they do not evaluate to anything
but in our language we are keeping if also as expressions which evaluate to either then branch or else branch
created IfExpr AST Node with Expressions : condition, then_expr, else_expr which is optional
and by similar logic to what we've bee doing previously, we create a case for If tokentype and for that, we process the three expressions using parse_expression() where else is optional so it is set to None, if exists then only we parse it and then finally return the If node


then we another useful thing which will help in error reporting
Spans
span is basically a pair of start and end locations, tokens had location value row and column
but Expressions can span upto multiple locations 
span is a dataclass consisting start and end both Location types
it helps get this kinda error reporting:
Error: Type mismatch in if expression
  if n < 2 1 else n * factorial(n - 1)
  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
update the Expression super class so it requires a span 
and all child classes are also updated to require it, they simply inherit the constructor from Expression parent using super().__init(span)
for a Number span is its location
for binary operation is it left.span.start to right.span.end
for If branch it is start at if(note it in a variable)
and end is end of else if else exist otherwise end of then
for identifiers it is the location if it is not a function call
if it is a function call then end will be at closing parenthesis )


now function declarations
here things go different since functions aren't values they do not evaluate to anything
they are just labelled blocks of code which can be called
when we write func factorial(n) : ..., we're saying here's a piece of code, and its name is factorial

so we need to create a new type of AST node
Function class is created with span, name as string, parameters as list of tokens and body as Expression or None
then a new parse_function method in parser
it does a similar job to function declaration parser
first it consumes the func keyword and mark it start for span
then assert and consume function name, (, and then start a while loop to fill the parameters list and consume if comma comes
and finally consume and assert ) and : and mark colon as end for span

then check if body is present since it is empty for extern functions
if it exists then parse_expression  and finally return the Function object with Span, name.value, parameters and body

it also took is_extern parameter by default to be true

extern functions have empty body only declaration and they can be called by linking the compiler binaries of other languages where they are defined, with our compiled code
we can call external C std lib functions like printf, putchard, malloc with it like extern func putchard(71)


now finally, we create a top level parser which will create a list of functions from the input source tokens
this is because it gives a uniform interface to whole program since everything becomes a function
simply loop through token list and if it is function then add it to list if it is a top level expression then wrap it in an anonymous function with empty paramters list and body as the expression itself


ANDDDDD finally compiler frontend is complete....

created a print_expr function for testing in __init__.py which shows the AST structure
a program in our language like
    func fib(n) :
        if n < 2
            n
        else
            fib(n - 1) + fib(n - 2)
gives result like
Function: fib
  Parameters: ['n']
  Body:
    IfExpr
      condition:
        BinaryOp(<)
          left:
            IdentifierExpr(n)
          right:
            NumberExpr(2)
      then:
        IdentifierExpr(n)
      else:
        BinaryOp(+)
          left:
            CallExpr
              callee: fib
              args:
                BinaryOp(-)
                  left:
                    IdentifierExpr(n)
                  right:
                    NumberExpr(1)
          right:
            CallExpr
              callee: fib
              args:
                BinaryOp(-)
                  left:
                    IdentifierExpr(n)
                  right:
                    NumberExpr(2)
