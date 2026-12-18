"""Lesson 6 baseline: code follows every link and sends every record up front; the model has no lookup tools.

Run:  python evaluate.py stage6_all --lesson6
"""
from stage6 import make_answer


async def write_answer(message):
    return await make_answer(message, "all-records")
