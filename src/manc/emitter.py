from manc.abstract import (
        Expression, NumberExpr, IdentifierExpr, BinaryOp,
        CallExpr, IfExpr, Function
        )
from manc.lexer import TokenType

# System V AMD64: first 6 integer arguments
ARG_REGISTERS = ["rdi", "rsi", "rdx", "rcx", "r8", "r9"]

class Emitter:
    def __init__(self):
        self.output: list[str] = []
        self.label_counter = 0
        self.params: dict[str, int] = {}  # param name -> stack offset

    def emit(self, line: str):
        """Add a line of assembly."""
        self.output.append(line)

    def emit_label(self, name: str):
        """Emit a label (no indentation)."""
        self.output.append(f"{name}:")

    def new_label(self, prefix: str = "L") -> str:
        """Generate a unique label for jumps."""
        label = f".{prefix}{self.label_counter}"
        self.label_counter += 1
        return label

    def get_output(self) -> str:
        return "\n".join(self.output)

    def emit_program(self, functions: list[Function]):
        self.emit(".section .text")
        self.emit("")

        has_main = any(f.name == "main" for f in functions)

        for func in functions:
            self.emit_function(func)

        if not has_main:
            # Find anonymous functions (top-level expressions)
            anon = [f for f in functions if f.name.startswith("__anon_")]
            if anon:
                self.emit(".globl main")
                self.emit_label("main")
                self.emit("    push %rbp")
                self.emit("    mov %rsp, %rbp")
                self.emit(f"    call {anon[-1].name}")
                self.emit("    mov %rbp, %rsp")
                self.emit("    pop %rbp")
                self.emit("    ret")    

    def emit_function(self, func: Function):
        """Emit a complete function."""
        if func.body is None:  # Skip extern declarations
            return

        # Figure out where each parameter lives
        self.params = {}
        for i, param in enumerate(func.parameters):
            if i < 6:
                # Register params get homed at negative offsets
                self.params[param.value] = -8 * (i + 1)
            else:
                # Stack overflow params at positive offsets
                # +16 because +0 = saved rbp, +8 = return address
                self.params[param.value] = 16 + (i - 6) * 8

        # How much stack space do we need?
        # At minimum, 48 bytes for homing 6 register params
        stack_space = 48
        # Align to 16 bytes (required by System V ABI)
        if stack_space % 16 != 0:
            stack_space += 8

        # Function label
        self.emit(f".globl {func.name}")
        self.emit_label(func.name)

        # Prologue
        self.emit("    push %rbp")
        self.emit("    mov %rsp, %rbp")
        self.emit(f"    sub ${stack_space}, %rsp")

        # Home register parameters
        for i in range(min(len(func.parameters), 6)):
            reg = ARG_REGISTERS[i]
            offset = -8 * (i + 1)
            self.emit(f"    mov %{reg}, {offset}(%rbp)")

        # Emit the function body
        self.emit_expression(func.body)

        # Epilogue
        self.emit("    mov %rbp, %rsp")
        self.emit("    pop %rbp")
        self.emit("    ret")
        self.emit("")

    def emit_expression(self, expr: Expression):
        """Emit code for an expression. Result goes in rax."""
        if isinstance(expr, NumberExpr):
            self.emit_number(expr)
        elif isinstance(expr, IdentifierExpr):
            self.emit_identifier(expr)
        elif isinstance(expr, BinaryOp):
            self.emit_binary_op(expr)
        elif isinstance(expr, CallExpr):
            self.emit_call(expr)
        elif isinstance(expr, IfExpr):
            self.emit_if(expr)
        else:
            raise Exception(f"Unknown expression: {type(expr)}")

    def emit_number(self, expr: NumberExpr):
        value = expr.value.value
        self.emit(f"    mov ${value}, %rax")

    def emit_identifier(self, expr: IdentifierExpr):
        name = expr.value.value
        if name not in self.params:
            raise Exception(f"Unknown variable: {name}")
        offset = self.params[name]
        self.emit(f"    mov {offset}(%rbp), %rax")


    def emit_binary_op(self, expr: BinaryOp):
        # Evaluate left side -> rax
        self.emit_expression(expr.left)
        # Save it
        self.emit("    push %rax")

        # Evaluate right side -> rax
        self.emit_expression(expr.right)
        # Move right to rbx
        self.emit("    mov %rax, %rbx")
        # Restore left to rax
        self.emit("    pop %rax")

        # Now: rax = left, rbx = right
        op = expr.op._type

        if op == TokenType.Plus:
            self.emit("    add %rbx, %rax")
        elif op == TokenType.Minus:
            self.emit("    sub %rbx, %rax")
        elif op == TokenType.Mul:
            self.emit("    imul %rbx, %rax")
        elif op == TokenType.Div:
            self.emit("    cqo")        # Sign-extend rax -> rdx:rax
            self.emit("    idiv %rbx")  # Divide rdx:rax by rbx
        elif op in (TokenType.Less, TokenType.Greater, TokenType.Equal):
            self.emit_comparison(op)
    def emit_comparison(self, op: TokenType):
        # Compare rax with rbx, set flags
        self.emit("    cmp %rbx, %rax")

        # Set low byte based on flags
        if op == TokenType.Less:
            self.emit("    setl %al")
        elif op == TokenType.Greater:
            self.emit("    setg %al")
        elif op == TokenType.Equal:
            self.emit("    sete %al")

        # Zero-extend byte to full register
        self.emit("    movzbl %al, %eax")

    def emit_if(self, expr: IfExpr):
        else_label = self.new_label("else")
        end_label = self.new_label("endif")

        # Evaluate condition -> rax
        self.emit_expression(expr.condition)

        # If false (zero), jump to else
        self.emit("    cmp $0, %rax")
        self.emit(f"    je {else_label}")

        # Then branch
        self.emit_expression(expr.then_expr)
        self.emit(f"    jmp {end_label}")

        # Else branch
        self.emit_label(else_label)
        if expr.else_expr:
            self.emit_expression(expr.else_expr)
        else:
            self.emit("    mov $0, %rax")

        self.emit_label(end_label)

    def emit_call(self, expr: CallExpr):
        num_args = len(expr.arguments)
        stack_args = max(0, num_args - 6)  # Args that go on stack
        reg_args = min(num_args, 6)        # Args that go in registers

        # System V requires 16-byte alignment before 'call'
        # If we push an odd number of 8-byte values, add padding
        needs_alignment = stack_args % 2 == 1
        if needs_alignment:
            self.emit("    sub $8, %rsp")

        # Push overflow arguments (7th, 8th, ...) in reverse order
        for i in range(num_args - 1, 5, -1):
            self.emit_expression(expr.arguments[i])
            self.emit("    push %rax")

        # Evaluate register arguments, save on stack temporarily
        for i in range(reg_args - 1, -1, -1):
            self.emit_expression(expr.arguments[i])
            self.emit("    push %rax")

        # Pop into argument registers
        for i in range(reg_args):
            reg = ARG_REGISTERS[i]
            self.emit(f"    pop %{reg}")

        # Make the call
        callee = expr.callee.value.value
        self.emit(f"    call {callee}")

        # Clean up stack
        cleanup = stack_args * 8
        if needs_alignment:
            cleanup += 8
        if cleanup > 0:
            self.emit(f"    add ${cleanup}, %rsp")            
