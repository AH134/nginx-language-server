"""Tests for directive completion and hover contexts."""

import textwrap
import unittest
from types import SimpleNamespace

from lsprotocol.types import (
    CompletionParams,
    Position,
    TextDocumentIdentifier,
    TextDocumentPositionParams,
)
from pygls.workspace import Document

from nginx_language_server.parser import nginxconf
from nginx_language_server.server import completion, hover

DOCUMENT_URI = "file:///nginx.conf"


def _language_server(source: str) -> SimpleNamespace:
    """Create the minimum server and document objects needed by a feature."""
    document = Document(uri=DOCUMENT_URI, source=source)
    workspace = SimpleNamespace(get_document=lambda uri: document)
    return SimpleNamespace(workspace=workspace)


def _completion_labels(source: str, line: int, character: int = 0) -> set[str]:
    """Return completion labels for a source line."""
    result = completion(
        _language_server(source),
        CompletionParams(
            text_document=TextDocumentIdentifier(uri=DOCUMENT_URI),
            position=Position(line=line, character=character),
        ),
    )
    if result is None:
        raise AssertionError("Expected completion items")
    return {item.label for item in result.items}


def _hover_documentation(source: str, line: int, character: int) -> str:
    """Return hover documentation at a source position."""
    result = hover(
        _language_server(source),
        TextDocumentPositionParams(
            text_document=TextDocumentIdentifier(uri=DOCUMENT_URI),
            position=Position(line=line, character=character),
        ),
    )
    if result is None:
        raise AssertionError("Expected hover information")
    return result.contents.value


class DirectiveContextTests(unittest.TestCase):
    """Verify root-level server blocks behave like HTTP-wrapped blocks."""

    def test_root_context_offers_http_server_block(self) -> None:
        labels = _completion_labels("server {\n  \n}", line=0)

        self.assertIn("server", labels)

    def test_partial_root_server_completion_matches_http_wrapped_server(
        self,
    ) -> None:
        root_source = "server {\n  lis\n}"
        http_source = "http {\n  server {\n  lis\n  }\n}"

        root_labels = _completion_labels(root_source, line=1, character=5)
        http_labels = _completion_labels(http_source, line=2, character=5)

        self.assertEqual(root_labels, http_labels)
        self.assertIn("listen", root_labels)

    def test_server_and_location_completion_matches_http_wrapped_config(
        self,
    ) -> None:
        root_source = """server {
    listen 80;
    server_name localhost;

    location / {
        root /var/www/html;
        index index.html index.htm;
        try_files $uri $uri/ =404;
    }

    location ~* \\.ya?ml$ {
        root /var/www/html;
        default_type text/yaml;
    }
}
"""
        http_source = "http {\n" + textwrap.indent(root_source, "    ") + "}\n"
        root_lines = root_source.splitlines()
        http_lines = http_source.splitlines()

        for directive_line in (
            "    listen 80;",
            "    location / {",
            "        root /var/www/html;",
            "        default_type text/yaml;",
        ):
            with self.subTest(directive=directive_line):
                root_line = root_lines.index(directive_line)
                http_line = http_lines.index("    " + directive_line)
                self.assertEqual(
                    _completion_labels(root_source, root_line),
                    _completion_labels(http_source, http_line),
                )

    def test_incomplete_location_directive_keeps_root_block_context(
        self,
    ) -> None:
        root_source = """# http {
server {
    listen 80;
    location / {
        root /var
    }
}
# }
"""
        http_source = """http {
server {
    listen 80;
    location / {
        root /var
    }
}
}
"""

        root_labels = _completion_labels(root_source, line=4, character=17)
        http_labels = _completion_labels(http_source, line=4, character=17)

        self.assertEqual(root_labels, http_labels)
        self.assertIn("alias", root_labels)
        self.assertNotIn("listen", root_labels)

    def test_empty_location_block_offers_location_directives(self) -> None:
        source = "server {\n  location / {\n    \n  }\n}"

        labels = _completion_labels(source, line=2, character=4)

        self.assertIn("alias", labels)
        self.assertNotIn("listen", labels)

    def test_root_server_hover_matches_http_wrapped_server(self) -> None:
        root_source = "server {\n  listen 80;\n}"
        http_source = "http {\n  server {\n    listen 80;\n  }\n}"

        root_documentation = _hover_documentation(
            root_source, line=1, character=5
        )
        http_documentation = _hover_documentation(
            http_source, line=2, character=7
        )

        self.assertEqual(root_documentation, http_documentation)

    def test_main_context_is_preserved_for_main_directives(self) -> None:
        symbols = nginxconf.convert("worker_processes 1;")

        self.assertEqual(symbols[0].contexts, [])


if __name__ == "__main__":
    unittest.main()
