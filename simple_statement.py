import sys
import ply.lex as lex
import ply.yacc as yacc

# LEXICAL ANALYZER

tokens = (
    'PROGRAM',
    'BEGIN',
    'END',
    'WRITELN',
    'ID',
    'STRING',
    'SEMI',
    'DOT',
    'LPAREN',
    'RPAREN',
)

t_SEMI   = r';'
t_DOT    = r'\.'
t_LPAREN = r'\('
t_RPAREN = r'\)'

t_ignore = ' \t'


def t_PROGRAM(t):
    r'PROGRAM'
    return t


def t_BEGIN(t):
    r'BEGIN'
    return t


def t_END(t):
    r'END'
    return t


def t_WRITELN(t):
    r'WRITELN'
    return t


def t_STRING(t):
    r'\'[^\']*\''
    t.value = t.value[1:-1]
    return t


def t_ID(t):
    r'[A-Za-z_][A-Za-z0-9_]*'
    return t


def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)


def t_error(t):
    print(f"Illegal character '{t.value[0]}'")
    t.lexer.skip(1)


lexer = lex.lex()

# SYNTAX ANALYZER

class ProgramNode:
    def __init__(self, name, stmt):
        self.name = name
        self.stmt = stmt


class WriteLnNode:
    def __init__(self, text):
        self.text = text


def p_program(p):
    'program : PROGRAM ID SEMI BEGIN stmt END DOT'
    p[0] = ProgramNode(p[2], p[5])


def p_stmt_writeln(p):
    'stmt : WRITELN LPAREN STRING RPAREN SEMI'
    p[0] = WriteLnNode(p[3])


def p_error(p):
    if p:
        print(f"Syntax error at token {p.type}, value '{p.value}'")
    else:
        print("Syntax error at EOF")


parser = yacc.yacc(start='program')

# INTERPRETER

def interpret(node):
    if isinstance(node, ProgramNode):
        interpret(node.stmt)
    elif isinstance(node, WriteLnNode):
        print(node.text)

def run_pascal_code(source: str) -> str:
    ast = parser.parse(source, lexer=lexer)

    output = []

    def capture_print(*args):
        output.append("".join(map(str, args)))

    global print
    real_print = print
    print = capture_print

    try:
        if ast is not None:
            interpret(ast)
    finally:
        print = real_print

    return "\n".join(output)
    
# MAIN

def main():
    if len(sys.argv) < 2:
        print("Usage: python simple_statement.py <file.pas>")
        return

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        source = f.read()

    result = run_pascal_code(source)
    print(result)


if __name__ == "__main__":
    main()