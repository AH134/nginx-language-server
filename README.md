# Nginx Language Server

[![image-version](https://img.shields.io/pypi/v/nginx-language-server.svg)](https://python.org/pypi/nginx-language-server)
[![image-license](https://img.shields.io/badge/license-GPL%203.0--only-orange)](https://python.org/pypi/jedi-language-server)
[![image-python-versions](https://img.shields.io/badge/python->=3.9-blue)](https://python.org/pypi/jedi-language-server)

A [Language Server](https://microsoft.github.io/language-server-protocol/) for `nginx.conf`.

Still under construction, expect big / potentially breaking changes for a while.

## Capabilities

nginx-language-server currently partially supports the following Language Server capabilities with more to be added in the future.

### Language Features

- [textDocument/completion](https://microsoft.github.io/language-server-protocol/specifications/specification-current/#textDocument_completion)
- [textDocument/hover](https://microsoft.github.io/language-server-protocol/specifications/specification-current/#textDocument_hover)

HTTP `server {}` blocks at the document root receive the same directive completion
and hover support as `server {}` blocks nested inside `http {}`. This supports
server configuration snippets that are commonly edited without their enclosing
`http` block, including directives inside nested `location {}` blocks and while
typing an incomplete directive.

## Installation

From your command line (bash / zsh), run:

```bash
pip install -U nginx-language-server
```

`-U` ensures that you're pulling the latest version from pypi.

Alternatively, consider using [pipx](https://github.com/pypa/pipx) to keep nginx-language-server isolated from your other Python dependencies.

### Install a local checkout or fork

To run a local clone instead of the published PyPI package, create a virtual
environment and install the checkout in editable mode:

```bash
cd nginx-language-server
python3.12 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/nginx-language-server --version
```

Editable mode makes the command use the source in this checkout. On Windows
PowerShell, create the environment with `py -3.12 -m venv .venv`, then use
`.venv\Scripts\python.exe` and
`.venv\Scripts\nginx-language-server.exe` in place of the paths under
`.venv/bin`.

## Editor Setup

The following instructions show how to use nginx-language-server with your development tooling. The instructions assume you have already installed nginx-language-server.

### Vim / Neovim

With [coc.nvim](https://github.com/neoclide/coc.nvim), put the following in `coc-settings.json`:

```json
{
  "languageserver": {
    "nginx-language-server": {
      "command": "nginx-language-server",
      "filetypes": ["nginx"],
      "rootPatterns": ["nginx.conf", ".git"]
    }
  }
}
```

In your vimrc, I recommend putting in the following lines to ensure variables complete / hover correctly:

```vim
augroup custom_nginx
  autocmd!
  autocmd FileType nginx setlocal iskeyword+=$
  autocmd FileType nginx let b:coc_additional_keywords = ['$']
augroup end
```

Alternatively, you can use [coc-nginx](https://github.com/yaegassy/coc-nginx).

```vim
let g:coc_global_extensions = ['@yaegassy/coc-nginx']
```

### Zed

Install the [Nginx extension for Zed](https://github.com/d1y/nginx-zed), then
point its `nginx` language server at the executable installed above. Add this
to Zed's `settings.json`, replacing the path with the absolute path to your
checkout:

```json
{
  "lsp": {
    "nginx": {
      "binary": {
        "path": "/absolute/path/to/nginx-language-server/.venv/bin/nginx-language-server"
      }
    }
  }
}
```

Restart the Nginx language server in Zed after changing the setting.

Note: this list is non-exhaustive. If you know of a great choice not included in this list, please submit a PR!

## Running tests

From the repository root, run the focused test suite with:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

## Command line

nginx-language-server can be run directly from the command line.

```console
$ nginx-language-server --help
usage: nginx-language-server [-h] [--version] [--tcp] [--host HOST]
                             [--port PORT] [--log-file LOG_FILE] [-v]

Nginx language server: an LSP server for nginx.conf.

optional arguments:
  -h, --help           show this help message and exit
  --version            display version information and exit
  --tcp                use TCP server instead of stdio
  --host HOST          host for TCP server (default 127.0.0.1)
  --port PORT          port for TCP server (default 2088)
  --log-file LOG_FILE  redirect logs to the given file instead of writing to
                       stderr
  -v, --verbose        increase verbosity of log output

Examples:

    Run from stdio: nginx-language-server
```

## Inspiration

The useful language data for nginx is ported from [vscode-nginx-conf-hint](https://github.com/hangxingliu/vscode-nginx-conf-hint). I would have used this library directly, but alas! It's written only for VSCode and I use Neovim.

## About this fork

I noticed that when writing a nginx.conf file, the server block does not get auto completition without the parent http block and thus this fork was born.

This repository is a fork of
[pappasam/nginx-language-server](https://github.com/pappasam/nginx-language-server),
originally written by Samuel Roeca. This fork adds completion and hover support
for HTTP `server {}` blocks at the document root, without an enclosing `http {}`
block.

For changes and issues specific to this fork, see
[AH134/nginx-language-server](https://github.com/AH134/nginx-language-server).
