# DevKit CLI 🛠️

**A zero-dependency Python developer Swiss Army Knife — 18 tools in one script.**

No installs, no pip, no venv. Just `python3 devkit.py <command>`.

## Quick Start

```bash
curl -O https://raw.githubusercontent.com/Alphaanon/devkit-cli/main/devkit.py
python3 devkit.py --help
```

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `json` | Pretty-print & validate JSON | `devkit.py json '{"a":1}'` |
| `uuid` | Generate UUID(s) | `devkit.py uuid 5` |
| `hash` | Hash text (md5/sha1/sha256/sha512) | `devkit.py hash sha256 "hello"` |
| `b64e` | Base64 encode | `devkit.py b64e "secret"` |
| `b64d` | Base64 decode | `devkit.py b64d "c2VjcmV0"` |
| `ts` | Timestamp ↔ datetime conversion | `devkit.py ts` / `devkit.py ts 1700000000` |
| `jwt` | Decode JWT tokens (no verification) | `devkit.py jwt "eyJ..."` |
| `regex` | Test regex patterns | `devkit.py regex "\d+" "abc123def"` |
| `pw` | Generate secure passwords | `devkit.py pw 20` |
| `slug` | Slugify text | `devkit.py slug "Hello World!"` |
| `colors` | Convert hex ↔ RGB colors | `devkit.py colors "#ff5733"` |
| `lorem` | Generate lorem ipsum text | `devkit.py lorem 3` |
| `csv2json` | Convert CSV to JSON | `devkit.py csv2json data.csv` |
| `serve` | Instant HTTP file server | `devkit.py serve 9000` |
| `port` | Check if a port is in use | `devkit.py port 8080` |
| `env` | Display environment variables | `devkit.py env PATH` |
| `size` | File/directory size | `devkit.py size .` |
| `ip` | Show public IP & geo info | `devkit.py ip` |

## Why DevKit?

- **Zero dependencies** — uses only Python's standard library
- **Single file** — copy it anywhere, it just works
- **18 tools** — covers the most common developer micro-tasks
- **Cross-platform** — works on Linux, macOS, Windows (Python 3.6+)
- **Offline-capable** — most commands work without internet

## License

MIT — do whatever you want with it.

## Support

If this tool saves you time, consider sending a small tip:

**ETH:** `0xea8047b3cbf39ac881f3129bd78dd4d86db171c6`

Built with focus and shipped fast. No bloat, no frameworks, no BS.
