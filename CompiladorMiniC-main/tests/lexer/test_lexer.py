"""Pruebas del analizador léxico de Mini C (proyecto 1)."""

from minic.diagnostics.diagnostic import Diagnostic
from minic.diagnostics import diagnostic_code
from minic.lexer import Lexer, Token, TokenType
from minic.output import format_diagnostic, format_token


def test_empty_source() -> None:
    tokens, diagnostics = Lexer("").scan()
    assert len(tokens) == 1
    assert tokens[0] == Token(TokenType.EOF, "", None, 1, 1)
    assert diagnostics == []


def test_whitespace_and_positions() -> None:
    source = "  \t\r  \n  x"
    tokens, diagnostics = Lexer(source).scan()
    assert diagnostics == []
    assert len(tokens) == 2
    # Line 1 has: 2 spaces (cols 1-2), 1 tab (col 3), 1 CR (col 4), 2 spaces (cols 5-6), newline
    # Line 2 has: 2 spaces (cols 1-2), x (col 3)
    assert tokens[0] == Token(TokenType.IDENTIFIER, "x", None, 2, 3)
    assert tokens[1] == Token(TokenType.EOF, "", None, 2, 4)


def test_keywords_vs_identifiers() -> None:
    source = "int while int2 whilex _var x123"
    tokens, diagnostics = Lexer(source).scan()
    assert diagnostics == []
    types_lexemes = [(t.type, t.lexeme) for t in tokens[:-1]]
    assert types_lexemes == [
        (TokenType.KW_INT, "int"),
        (TokenType.KW_WHILE, "while"),
        (TokenType.IDENTIFIER, "int2"),
        (TokenType.IDENTIFIER, "whilex"),
        (TokenType.IDENTIFIER, "_var"),
        (TokenType.IDENTIFIER, "x123"),
    ]


def test_operators_single_and_double() -> None:
    source = "= == != + - ( ) { } ;"
    tokens, diagnostics = Lexer(source).scan()
    assert diagnostics == []
    types = [t.type for t in tokens[:-1]]
    assert types == [
        TokenType.ASSIGN,
        TokenType.EQUAL_EQUAL,
        TokenType.NOT_EQUAL,
        TokenType.PLUS,
        TokenType.MINUS,
        TokenType.LPAREN,
        TokenType.RPAREN,
        TokenType.LBRACE,
        TokenType.RBRACE,
        TokenType.SEMICOLON,
    ]


def test_integer_literals() -> None:
    source = "0 42 007"
    tokens, diagnostics = Lexer(source).scan()
    assert diagnostics == []
    assert tokens[0] == Token(TokenType.INTEGER_LITERAL, "0", 0, 1, 1)
    assert tokens[1] == Token(TokenType.INTEGER_LITERAL, "42", 42, 1, 3)
    assert tokens[2] == Token(TokenType.INTEGER_LITERAL, "007", 7, 1, 6)


def test_number_followed_by_letters_and_negative_number() -> None:
    source = "12abc -5"
    tokens, diagnostics = Lexer(source).scan()
    assert diagnostics == []
    assert tokens[0] == Token(TokenType.INTEGER_LITERAL, "12", 12, 1, 1)
    assert tokens[1] == Token(TokenType.IDENTIFIER, "abc", None, 1, 3)
    assert tokens[2] == Token(TokenType.MINUS, "-", None, 1, 7)
    assert tokens[3] == Token(TokenType.INTEGER_LITERAL, "5", 5, 1, 8)


def test_skill_section_7_case_1() -> None:
    source = "int2 = 12abc;\nwhilex == -5"
    tokens, diagnostics = Lexer(source).scan()
    assert diagnostics == []
    expected_output = [
        "IDENTIFIER 'int2' 1 1",
        "ASSIGN '=' 1 6",
        "INTEGER_LITERAL '12' 1 8",
        "IDENTIFIER 'abc' 1 10",
        "SEMICOLON ';' 1 13",
        "IDENTIFIER 'whilex' 2 1",
        "EQUAL_EQUAL '==' 2 8",
        "MINUS '-' 2 11",
        "INTEGER_LITERAL '5' 2 12",
        "EOF '' 2 13",
    ]
    formatted = [format_token(t) for t in tokens]
    assert formatted == expected_output


def test_skill_section_7_case_2_with_errors() -> None:
    source = "int x = @;\nx ! = 0; // fin"
    tokens, diagnostics = Lexer(source).scan()

    expected_tokens = [
        "KW_INT 'int' 1 1",
        "IDENTIFIER 'x' 1 5",
        "ASSIGN '=' 1 7",
        "SEMICOLON ';' 1 10",
        "IDENTIFIER 'x' 2 1",
        "ASSIGN '=' 2 5",
        "INTEGER_LITERAL '0' 2 7",
        "SEMICOLON ';' 2 8",
        "IDENTIFIER 'fin' 2 13",
        "EOF '' 2 16",
    ]
    expected_diagnostics = [
        "LEX001 error 1:9 Carácter no reconocido: '@'",
        "LEX001 error 2:3 Carácter no reconocido: '!'",
        "LEX001 error 2:10 Carácter no reconocido: '/'",
        "LEX001 error 2:11 Carácter no reconocido: '/'",
    ]

    assert [format_token(t) for t in tokens] == expected_tokens
    assert [format_diagnostic(d) for d in diagnostics] == expected_diagnostics


def test_format_token_and_format_diagnostic() -> None:
    token = Token(TokenType.KW_INT, "int", None, 1, 1)
    assert format_token(token) == "KW_INT 'int' 1 1"

    diag = Diagnostic(diagnostic_code.LEX001, diagnostic_code.ERROR, "Carácter no reconocido: '!'", 1, 3)
    assert format_diagnostic(diag) == "LEX001 error 1:3 Carácter no reconocido: '!'"
