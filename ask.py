"""Ask the curriculum a question from the terminal.

    python ask.py "How many credits is the B.Tech AI&DS program?"
    python ask.py            (interactive mode)
"""
import sys
sys.path.insert(0, "assistant")
from rag import Assistant, DEFAULT_MODEL

bot = Assistant()
print(f"CurriculumGPT ready: {len(bot.pages)} pages, {len(bot.chunks)} chunks, model {DEFAULT_MODEL} (running locally)\n")


def show(q):
    r = bot.answer(q)
    print("ANSWER :", r["answer"])
    print(f"TIME   : {r['seconds']} s")
    print("SOURCES:")
    for s in r["sources"]:
        print(f"  - page {s['page']} (score {s['score']}): {s['passage'][:160]}...")
    print()


if len(sys.argv) > 1:
    show(" ".join(sys.argv[1:]))
else:
    while True:
        q = input("Question (blank to quit): ").strip()
        if not q:
            break
        show(q)
