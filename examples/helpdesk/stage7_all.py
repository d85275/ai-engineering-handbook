"""Lesson 7 baseline: code follows every link and sends every record up front; the model has no lookup tools.

Run:  python evaluate.py stage7_all --lesson7
"""
from stage7 import make_answer


async def write_answer(message):
    return await make_answer(message, "all-records")
