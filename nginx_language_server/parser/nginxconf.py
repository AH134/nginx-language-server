"""The main module."""

import os
from tempfile import NamedTemporaryFile
from typing import Any, Dict, List, NamedTuple, Optional

import crossplane


class ParsedSymbol(NamedTuple):
    """Expected dictionary."""

    args: List[str]
    directive: str
    line: int
    contexts: List[str]
    block: bool


ParsedSymbols = Dict[int, ParsedSymbol]


def _convert(
    parsed_symbols: ParsedSymbols,
    list_dicts: List[Dict[str, Any]],
    contexts: List[str],
    line_offset: int = 0,
) -> None:
    """Load the first arg using data from the second and third args."""
    for my_dict in list_dicts:
        line_number = my_dict["line"] - 1 - line_offset
        parsed_symbols[line_number] = ParsedSymbol(
            args=my_dict["args"],
            directive=my_dict["directive"],
            line=line_number,
            contexts=contexts,
            block="block" in my_dict,
        )
        if "block" in my_dict:
            new_contexts = contexts + [my_dict["directive"]]
            _convert(
                parsed_symbols, my_dict["block"], new_contexts, line_offset
            )


def convert(code: str) -> ParsedSymbols:
    """Load and parse symbols into a container for future processing."""
    with NamedTemporaryFile(mode="w", delete=False) as nginx:
        nginx.write(code)
    try:
        response = crossplane.parse(nginx.name)
        parsed = response["config"][0]["parsed"]
        line_offset = 0
        errors = response["config"][0]["errors"]
        if response["status"] != "ok" and any(
            '"server" directive is not allowed here' in error["error"]
            for error in errors
        ):
            with open(nginx.name, "w", encoding="UTF-8") as nginx_file:
                nginx_file.write("http {\n" + code + "\n}")
            wrapped_response = crossplane.parse(nginx.name)
            wrapped_parsed = wrapped_response["config"][0]["parsed"]
            if (
                wrapped_parsed
                and wrapped_parsed[0]["directive"] == "http"
                and "block" in wrapped_parsed[0]
            ):
                parsed = wrapped_parsed[0]["block"]
                line_offset = 1
        result: ParsedSymbols = {}
        _convert(result, parsed, [], line_offset)
        return result
    finally:
        os.remove(nginx.name)


def find(
    parsed_symbols: ParsedSymbols, start: int, code: Optional[str] = None
) -> Optional[ParsedSymbol]:
    """Find a symbol starting at a line number and searching backwards."""
    for i in range(50):
        if start - i in parsed_symbols:
            symbol = parsed_symbols[start - i]
            if (
                code is not None
                and symbol.block
                and start > symbol.line
                and _block_is_open(code, symbol.line, start)
            ):
                return symbol._replace(
                    contexts=symbol.contexts + [symbol.directive]
                )
            return symbol
    return None


def _block_is_open(code: str, opening_line: int, target_line: int) -> bool:
    """Check whether the cursor line is still inside a block."""
    depth = 0
    for line in code.splitlines()[opening_line:target_line]:
        quoted = False
        quote = ""
        escaped = False
        for character in line:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif quoted:
                if character == quote:
                    quoted = False
            elif character in ('"', "'"):
                quoted = True
                quote = character
            elif character == "#":
                break
            elif character == "{":
                depth += 1
            elif character == "}":
                depth -= 1
    return depth > 0
