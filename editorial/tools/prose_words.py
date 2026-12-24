"""Count a lesson's prose words: everything except fenced code and table rows."""
import re
import sys

for path in sys.argv[1:]:
    text = open(path).read()
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    lines = [l for l in text.splitlines() if not l.lstrip().startswith("|")]
    print(len("\n".join(lines).split()), path)
