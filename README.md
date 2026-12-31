# Huffman File Compressor

A small program that compresses one file with Huffman coding and restores it
byte for byte. Written in Python for the Data Structures and Algorithms
mini-project.

## Requirements
Python 3.7 or newer. Nothing to build or install.
On some computers the command is `python3` instead of `python`.

## Run

    python src/huff.py compress notes.txt notes.huf
    python src/huff.py decompress notes.huf restored.txt

## Test

    python tests/test.py

This creates the test files in `tests/files/`, compresses and decompresses each one
in separate runs, compares them byte by byte and checks that damaged archives
are rejected.

## Files
- `src/huff.py` - the compressor
- `tests/test.py` - generates the test files and runs the tests
- `REPORT.md` - project report