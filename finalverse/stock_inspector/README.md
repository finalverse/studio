# Stock inspector

Author or check one aggregate material summary with Python 3.10 or later. The tool reads a regular UTF-8 file or standard input and prints its result. It runs offline using only the Python standard library. It never changes the input or saves a scene.

From this directory, create a summary and inspect the same counts.

```sh
python3 inspect_stock.py create --row Tiles 12 8 4 3 1 4 --row Pegs 5 5 0 5 0 0 > summary.json
python3 inspect_stock.py inspect summary.json
python3 inspect_stock.py create --row Tiles 12 8 4 3 1 4 | python3 inspect_stock.py inspect -
python3 -B -m unittest discover
```

## Format

The top-level JSON object has exactly two keys. The schema string is `finalverse.stock-summary/v1`. The rows array holds 1 to 256 objects. Each row has the following fields in the order used by the create command.

| Field | Meaning |
|---|---|
| label | Unique material label |
| initial | Starting raw units |
| made | Finished units produced |
| used | Finished units put to use |
| held | Finished units remaining |
| discarded | Finished units discarded |
| raw | Unprocessed units remaining |

Use one consistent unit per row and one raw unit per finished unit. The inspector checks both `initial = made + raw` and `made = used + held + discarded`. It does not infer these counts, check ownership or attest to their source.

Labels use 1 to 48 ASCII letters, digits, spaces, underscores, periods or hyphens. Start with a letter or digit and omit trailing spaces. Labels are unique regardless of case. Counts are integers from 0 to 9007199254740991. Unknown fields, duplicate keys and files larger than 128 KiB are rejected. Validation errors exit with status 2 before printing any table.
