"""Lesson 7, the code design: code follows every link and sends every record up front; the model has no lookup tools.

Run:  python lesson7_code.py repair-returned          (one message: each tool call, then what the customer gets)
      python evaluate.py lesson7_code --lesson7
"""
import lesson7


async def write_answer(message):
    return await lesson7.make_answer(message, "all-records")


if __name__ == "__main__":
    import asyncio
    asyncio.run(lesson7.main(write_answer))
