# Pascal.py
# Simple Pascal-like Interpreter (No 2: Simple Arithmetic Expression)

import sys
import ply.lex as lex
import ply.yacc as yacc

# LEXER

reserved = {
    "PROGRAM": "PROGRAM",
    "VAR": "VAR",
    "BEGIN": "BEGIN",
    "END": "END",
    "INTEGER": "INTEGER",
    "REAL": "REAL",
    "WRITELN": "WRITELN",
}

tokens = [
    "ID",
    "ICONST",
    "RCONST",
    "STRING",

    "PLUS", "MINUS", "TIMES", "DIVIDE",
    "ASSIGN",

    "LPAREN", "RPAREN",
    "SEMI", "COLON", "COMMA", "DOT",
] + list(reserved.values())

t_PLUS   = r"\+"
t_MINUS  = r"-"
t_TIMES  = r"\*"
t_DIVIDE = r"/"

t_ASSIGN = r":="

t_LPAREN = r"\("
t_RPAREN = r"\)"

t_SEMI   = r";"
t_COLON  = r":"
t_COMMA  = r","
t_DOT    = r"\."

t_ignore = " \t\r"

def t_LINECOMMENT(t):
    r"//[^\n]*"
    pass

def t_BLOCKCOMMENT(t):
    r"\{[^}]*\}"
    pass

def t_STRING(t):
    # Pascal single-quoted string; allow doubled single quotes inside: 'it''s ok'
    r"'([^']|(''))*'"
    s = t.value[1:-1]          # remove outer quotes
    s = s.replace("''", "'")   # '' -> '
    t.value = s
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
    t.value = up if t.type != "ID" else t.value  # keep user ID case if you want; here keep original
    return t

def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)

def t_error(t):
    raise SyntaxError(f"Illegal character {t.value[0]!r} at line {t.lexer.lineno}")

lexer = lex.lex()

# PARSER (AST)

precedence = (
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE"),
    ("right", "UMINUS"),
)

# Helpers for AST nodes
def n_num(v):        return ("num", v)
def n_var(name):     return ("var", name)
def n_bin(op,a,b):   return ("binop", op, a, b)
def n_uminus(a):     return ("uminus", a)
def n_str(s):        return ("str", s)

# program : PROGRAM ID ; opt_var block .
def p_program(p):
    "program : PROGRAM ID SEMI opt_var block DOT"
    p[0] = ("program", p[2], p[4], p[5])

def p_opt_var(p):
    """opt_var : VAR decls
               | empty"""
    p[0] = p[2] if len(p) == 3 else []

# decls : decl ; | decls decl ;
def p_decls(p):
    """decls : decl SEMI
             | decls decl SEMI"""
    if len(p) == 3:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[2]]

def p_decl(p):
    "decl : id_list COLON type_spec"
    p[0] = ("decl", p[1], p[3])  # (ids, type)

def p_id_list(p):
    """id_list : ID
               | id_list COMMA ID"""
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]

def p_type_spec(p):
    """type_spec : INTEGER
                 | REAL"""
    p[0] = p[1].lower()

def p_block(p):
    "block : BEGIN stmt_seq END"
    p[0] = ("block", p[2])

# allow trailing semicolon before END
def p_stmt_seq(p):
    """stmt_seq : stmt
                | stmt_seq SEMI stmt
                | stmt_seq SEMI
                | empty"""
    if len(p) == 2:
        # stmt OR empty
        if p[1] is None:
            p[0] = []
        else:
            p[0] = [p[1]]
    elif len(p) == 4:
        # stmt_seq ; stmt
        p[0] = p[1] + [p[3]]
    else:
        # stmt_seq ;
        p[0] = p[1]

def p_stmt(p):
    """stmt : assignment
            | writeln"""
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
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]

def p_write_arg(p):
    """write_arg : STRING
                 | expr"""
    if isinstance(p[1], str):
        p[0] = n_str(p[1])
    else:
        p[0] = p[1]

def p_expr(p):
    """expr : expr PLUS term
            | expr MINUS term
            | term"""
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = n_bin(p[2], p[1], p[3])

def p_term(p):
    """term : term TIMES factor
            | term DIVIDE factor
            | factor"""
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = n_bin(p[2], p[1], p[3])

def p_factor(p):
    """factor : ICONST
              | RCONST
              | ID
              | LPAREN expr RPAREN
              | MINUS factor %prec UMINUS"""
    if len(p) == 2:
        if isinstance(p[1], int) or isinstance(p[1], float):
            p[0] = n_num(p[1])
        else:
            p[0] = n_var(p[1])
    elif len(p) == 4:
        p[0] = p[2]
    else:
        p[0] = n_uminus(p[2])

def p_empty(p):
    "empty :"
    p[0] = None

def p_error(p):
    if p:
        raise SyntaxError(f"Syntax error at token {p.type}({p.value!r}) line {getattr(p, 'lineno', '?')}")
    raise SyntaxError("Syntax error at EOF")

parser = yacc.yacc(start="program")

# INTERPRETER

class RuntimeErrorPascal(Exception):
    pass

def format_real_pascal(x: float) -> str:
    """
    Biar mirip output Pascal REAL default (contoh: 2.0000000000000000E+001).
    Python biasanya E+01, kita pad jadi 3 digit exponent.
    """
    s = "{:.16E}".format(float(x))  # e.g. 2.0000000000000000E+01
    mant, exp = s.split("E")
    sign = exp[0]                   # + or -
    digits = exp[1:].zfill(3)       # 01 -> 001
    return f"{mant}E{sign}{digits}"

def eval_expr(node, symtab):
    kind = node[0]

    if kind == "num":
        return node[1]

    if kind == "var":
        name = node[1]
        if name not in symtab:
            raise RuntimeErrorPascal(f"Undeclared variable: {name}")
        return symtab[name]["value"]

    if kind == "uminus":
        v = eval_expr(node[1], symtab)
        return -v

    if kind == "binop":
        op, a, b = node[1], node[2], node[3]
        va = eval_expr(a, symtab)
        vb = eval_expr(b, symtab)

        if op == "+":
            return va + vb
        if op == "-":
            return va - vb
        if op == "*":
            return va * vb
        if op == "/":
            # Pascal "/" = real division
            return float(va) / float(vb)

        raise RuntimeErrorPascal(f"Unknown operator: {op}")

    raise RuntimeErrorPascal(f"Unknown expr node: {node}")

def exec_stmt(stmt, symtab):
    stype = stmt[0]

    if stype == "assign":
        name, expr = stmt[1], stmt[2]
        if name not in symtab:
            raise RuntimeErrorPascal(f"Undeclared variable: {name}")

        v = eval_expr(expr, symtab)
        vtype = symtab[name]["type"]

        if vtype == "integer":
            symtab[name]["value"] = int(v)
        elif vtype == "real":
            symtab[name]["value"] = float(v)
        else:
            raise RuntimeErrorPascal(f"Unknown type for {name}: {vtype}")

        return

    if stype == "writeln":
        args = stmt[1]
        out_parts = []
        for a in args:
            if a[0] == "str":
                out_parts.append(a[1])
            else:
                v = eval_expr(a, symtab)
                if isinstance(v, float):
                    out_parts.append(format_real_pascal(v))
                else:
                    out_parts.append(str(int(v)))
        print("".join(out_parts))
        return

    raise RuntimeErrorPascal(f"Unknown statement: {stmt}")

def run(ast):
    # ast = ("program", progname, decls, ("block", stmts))
    _, progname, decls, block = ast
    _, stmts = block

    # symbol table: name -> {type, value}
    symtab = {}

    # declare variables
    for d in decls:
        _, ids, tname = d
        for varname in ids:
            if varname in symtab:
                raise RuntimeErrorPascal(f"Duplicate declaration: {varname}")
            symtab[varname] = {
                "type": tname,
                "value": 0 if tname == "integer" else 0.0
            }

    # execute statements
    for s in stmts:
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