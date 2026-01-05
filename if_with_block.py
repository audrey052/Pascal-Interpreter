# COMPILATION TECHNIQUE LA09
# 2702343302  Audrey Theodora Phang
# 2702213764  Elena Nathanielle Budiman Angkawi
# 2702217610  Felicia Audrey Tanujaya
# 2702287655  Surya Dharma Putra
# 2702216053  Aurelia Yap

import sys
import ply.lex as lex
import ply.yacc as yacc

reserved = {
    "PROGRAM": "PROGRAM",
    "VAR": "VAR",
    "BEGIN": "BEGIN",
    "END": "END",
    "INTEGER": "INTEGER",
    "REAL": "REAL",
    "WRITELN": "WRITELN",
    "IF": "IF",
    "THEN": "THEN",
    "ELSE": "ELSE",
}

tokens = [
    "ID",
    "ICONST",
    "RCONST",
    "STRING",

    "PLUS", "MINUS", "TIMES", "DIVIDE",
    "ASSIGN",

    "EQ", "NEQ", "LT", "LE", "GT", "GE",

    "LPAREN", "RPAREN",
    "SEMI", "COLON", "COMMA", "DOT",
] + list(reserved.values())

# Operators
t_PLUS   = r"\+"
t_MINUS  = r"-"
t_TIMES  = r"\*"
t_DIVIDE = r"/"
t_ASSIGN = r":="

# Relational operators
t_EQ  = r"="
t_NEQ = r"<>"
t_LE  = r"<="
t_LT  = r"<"
t_GE  = r">="
t_GT  = r">"

# Symbols
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_SEMI   = r";"
t_COLON  = r":"
t_COMMA  = r","
t_DOT    = r"\."

t_ignore = " \t\r"

def t_STRING(t):
    r"'([^']|(''))*'"
    t.value = t.value[1:-1].replace("''", "'")
    return t

def t_RCONST(t):
    r"\d+\.\d+"
    t.value = float(t.value)
    return t

def t_ICONST(t):
    r"\d+"
    t.value = int(t.value)
    return t

def t_ID(t):
    r"[A-Za-z_][A-Za-z0-9_]*"
    up = t.value.upper()
    t.type = reserved.get(up, "ID")
    t.value = up if t.type != "ID" else t.value
    return t

def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)

def t_error(t):
    raise SyntaxError(f"Illegal character {t.value[0]!r}")

lexer = lex.lex()

precedence = (
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE"),
    ("nonassoc", "LT", "LE", "GT", "GE", "EQ", "NEQ"),
)

def n_num(v): return ("num", v)
def n_var(n): return ("var", n)
def n_bin(op, a, b): return ("binop", op, a, b)
def n_rel(op, a, b): return ("relop", op, a, b)
def n_str(s): return ("str", s)

def p_program(p):
    "program : PROGRAM ID SEMI opt_var block DOT"
    p[0] = ("program", p[2], p[4], p[5])

def p_opt_var(p):
    """opt_var : VAR decls
               | empty"""
    p[0] = p[2] if len(p) == 3 else []

def p_decls(p):
    """decls : decl SEMI
             | decls decl SEMI"""
    p[0] = [p[1]] if len(p) == 3 else p[1] + [p[2]]

def p_decl(p):
    "decl : id_list COLON type_spec"
    p[0] = ("decl", p[1], p[3])

def p_id_list(p):
    """id_list : ID
               | id_list COMMA ID"""
    p[0] = [p[1]] if len(p) == 2 else p[1] + [p[3]]

def p_type_spec(p):
    """type_spec : INTEGER
                 | REAL"""
    p[0] = p[1].lower()

def p_block(p):
    "block : BEGIN stmt_seq END"
    p[0] = ("block", p[2])

def p_stmt_seq(p):
    """stmt_seq : stmt
                | stmt_seq SEMI stmt
                | stmt_seq SEMI
                | empty"""
    if len(p) == 2:
        p[0] = [] if p[1] is None else [p[1]]
    elif len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = p[1]

def p_stmt(p):
    """stmt : assignment
            | writeln
            | if_stmt"""
    p[0] = p[1]

def p_assignment(p):
    "assignment : ID ASSIGN expr"
    p[0] = ("assign", p[1], p[3])

def p_writeln(p):
    "writeln : WRITELN LPAREN write_args RPAREN"
    p[0] = ("writeln", p[3])

def p_write_args(p):
    """write_args : write_arg
                  | write_args COMMA write_arg"""
    p[0] = [p[1]] if len(p) == 2 else p[1] + [p[3]]

def p_write_arg(p):
    """write_arg : STRING
                 | expr"""
    p[0] = n_str(p[1]) if isinstance(p[1], str) else p[1]

# IF statement
def p_if_stmt(p):
    """if_stmt : IF condition THEN block
               | IF condition THEN block ELSE block"""
    p[0] = ("if", p[2], p[4], p[6] if len(p) == 7 else None)

def p_condition(p):
    """condition : expr relop expr
                 | LPAREN condition RPAREN"""
    if p.slice[1].type == "LPAREN":
        # ( condition )
        p[0] = p[2]
    else:
        # expr relop expr
        p[0] = n_rel(p[2], p[1], p[3])

def p_relop(p):
    """relop : LT
             | LE
             | GT
             | GE
             | EQ
             | NEQ"""
    p[0] = p[1]

def p_expr(p):
    """expr : expr PLUS term
            | expr MINUS term
            | term"""
    p[0] = p[1] if len(p) == 2 else n_bin(p[2], p[1], p[3])

def p_term(p):
    """term : term TIMES factor
            | term DIVIDE factor
            | factor"""
    p[0] = p[1] if len(p) == 2 else n_bin(p[2], p[1], p[3])

def p_factor(p):
    """factor : ICONST
              | RCONST
              | ID
              | LPAREN expr RPAREN"""
    if len(p) == 2:
        p[0] = n_num(p[1]) if isinstance(p[1], (int, float)) else n_var(p[1])
    else:
        p[0] = p[2]

def p_empty(p):
    "empty :"
    p[0] = None

parser = yacc.yacc(start="program")

def eval_expr(node, symtab):
    if node[0] == "num":
        return node[1]
    if node[0] == "var":
        return symtab[node[1]]
    if node[0] == "binop":
        op, a, b = node[1], node[2], node[3]
        va, vb = eval_expr(a, symtab), eval_expr(b, symtab)
        return {
            "+": va + vb,
            "-": va - vb,
            "*": va * vb,
            "/": va / vb
        }[op]

def eval_condition(node, symtab):
    _, op, a, b = node
    va = eval_expr(a, symtab)
    vb = eval_expr(b, symtab)

    return {
        "<": va < vb,
        "<=": va <= vb,
        ">": va > vb,
        ">=": va >= vb,
        "=": va == vb,
        "<>": va != vb
    }[op]

def exec_stmt(stmt, symtab):
    if stmt[0] == "assign":
        symtab[stmt[1]] = eval_expr(stmt[2], symtab)

    elif stmt[0] == "writeln":
        out = []
        for a in stmt[1]:
            out.append(a[1] if a[0] == "str" else str(eval_expr(a, symtab)))
        print("".join(out))

    elif stmt[0] == "if":
        _, cond, then_blk, else_blk = stmt
        block = then_blk if eval_condition(cond, symtab) else else_blk
        if block:
            for s in block[1]:
                exec_stmt(s, symtab)

def run(ast):
    _, _, decls, block = ast
    symtab = {}
    for d in decls:
        for v in d[1]:
            symtab[v] = 0
    for s in block[1]:
        exec_stmt(s, symtab)

def run_pascal_code(source: str) -> str:
    ast = parser.parse(source, lexer=lexer)

    output = []

    def capture_print(*args):
        output.append("".join(map(str, args)))

    global print
    real_print = print
    print = capture_print

    try:
        run(ast)
    finally:
        print = real_print

    return "\n".join(output)

def main():
    if len(sys.argv) < 2:
        print("Usage: python Pascal.py <file.pas>")
        return

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        source = f.read()

    result = run_pascal_code(source)
    print(result)

if __name__ == "__main__":
    main()