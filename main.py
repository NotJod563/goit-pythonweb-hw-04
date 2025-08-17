import asyncio
import argparse
import shutil
import logging
from pathlib import Path
from aiopath import AsyncPath

logging.basicConfig(
    filename="errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


async def copy_file(file_path: AsyncPath, output_dir: AsyncPath):
    try:
        ext = file_path.suffix.lower().lstrip(".") or "no_extension"
        target_folder = output_dir / ext
        await target_folder.mkdir(parents=True, exist_ok=True)

        target_path = target_folder / file_path.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_path)

    except Exception as e:
        logging.error(f"Error copying {file_path}: {e}")


async def read_folder(source_dir: AsyncPath, output_dir: AsyncPath):
    tasks = []

    for path in Path(source_dir).rglob("*"):
        apath = AsyncPath(path)
        if await apath.is_file():
            tasks.append(copy_file(apath, output_dir))

    await asyncio.gather(*tasks)


def main():
    parser = argparse.ArgumentParser(description="Async file sorter by extension.")
    parser.add_argument("source", type=str, help="Path to source folder")
    parser.add_argument("output", type=str, help="Path to output folder")
    args = parser.parse_args()

    source = AsyncPath(args.source)
    output = AsyncPath(args.output)

    asyncio.run(read_folder(source, output))


if __name__ == "__main__":
    main()
