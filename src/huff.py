# Huffman file compressor
# usage: python huff.py compress   input output
#        python huff.py decompress input output

import heapq
import os
import sys


class Node:
    def __init__(self, freq, smallest, byte=None, left=None, right=None):
        self.freq = freq
        self.smallest = smallest  # smallest byte under this node, for ties
        self.byte = byte          # only leaves have a byte
        self.left = left
        self.right = right


def build_tree(freq):
    # The heap sorts by frequency first, then by smallest byte (the tie rule).
    # Two nodes never share a smallest byte, so the Node itself is never compared.
    heap = []
    for byte, count in freq.items():
        heapq.heappush(heap, (count, byte, Node(count, byte, byte)))

    while len(heap) > 1:
        first = heapq.heappop(heap)[2]
        second = heapq.heappop(heap)[2]
        parent = Node(first.freq + second.freq,
                      min(first.smallest, second.smallest),
                      left=first, right=second)
        heapq.heappush(heap, (parent.freq, parent.smallest, parent))

    return heap[0][2]


def make_codes(node, path, codes):
    if node.byte is not None:  # leaf
        codes[node.byte] = path
        return
    make_codes(node.left, path + "0", codes)
    make_codes(node.right, path + "1", codes)


def compress(data):
    freq = {}
    for byte in data:
        freq[byte] = freq.get(byte, 0) + 1

    header = "HUF1\n" + str(len(freq)) + "\n"
    for byte in sorted(freq):
        header += str(byte) + " " + str(freq[byte]) + "\n"
    archive = bytearray(header.encode("ascii"))

    # empty file or only one kind of byte: the header is enough
    if len(freq) < 2:
        return archive

    codes = {}
    make_codes(build_tree(freq), "", codes)

    current = 0  # the byte we are filling
    used = 0     # how many bits are in it
    for byte in data:
        for bit in codes[byte]:
            current = current * 2 + int(bit)
            used += 1
            if used == 8:
                archive.append(current)
                current = 0
                used = 0

    if used > 0:  # pad the last byte with zeros
        archive.append(current << (8 - used))

    return archive


def read_line(archive, pos):
    end = archive.find(b"\n", pos)
    if end == -1:
        raise ValueError("header is cut off or a table entry is missing")
    return archive[pos:end], end + 1


def to_number(text):
    # digits only, no leading zeros
    if not text.isdigit() or (len(text) > 1 and text.startswith(b"0")):
        raise ValueError("bad number in header (table entry missing or damaged)")
    return int(text)


def read_header(archive):
    if not archive.startswith(b"HUF1\n"):
        raise ValueError("invalid signature, this is not a HUF1 file")

    line, pos = read_line(archive, 5)
    k = to_number(line)
    if k > 256:
        raise ValueError("byte count is more than 256")

    freq = {}
    last = -1
    for i in range(k):
        line, pos = read_line(archive, pos)
        parts = line.split(b" ")
        if len(parts) != 2:
            raise ValueError("missing or damaged table entry")
        byte = to_number(parts[0])
        count = to_number(parts[1])
        if byte > 255 or byte <= last or count == 0:
            raise ValueError("missing or damaged table entry")
        freq[byte] = count
        last = byte

    return freq, archive[pos:]


def decompress(archive):
    freq, payload = read_header(archive)
    total = sum(freq.values())
    output = bytearray()

    if len(freq) < 2:
        if payload:
            raise ValueError("unexpected data after the header")
        for byte, count in freq.items():
            output = bytes([byte]) * count
        return output

    root = build_tree(freq)
    node = root
    used_bytes = 0
    for value in payload:
        if len(output) == total:
            break
        used_bytes += 1
        for shift in range(7, -1, -1):  # highest bit first
            if (value >> shift) & 1:
                node = node.right
            else:
                node = node.left

            if node.byte is not None:
                output.append(node.byte)
                node = root
                if len(output) == total:
                    break  # the rest is padding

    if len(output) < total:
        raise ValueError("payload ended too early, file is damaged")
    if used_bytes < len(payload):
        raise ValueError("extra data after the payload")

    return output


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("compress", "decompress"):
        print("usage: python huff.py compress|decompress input output")
        sys.exit(1)

    command, source, target = sys.argv[1:]

    try:
        if os.path.exists(target) and os.path.samefile(source, target):
            raise ValueError("input and output must be different files")

        with open(source, "rb") as f:
            data = f.read()

        if command == "compress":
            result = compress(data)
        else:
            result = decompress(data)

        # written only after everything worked, so no half-restored files
        with open(target, "wb") as f:
            f.write(result)
    except (OSError, ValueError, MemoryError, OverflowError) as error:
        print("Error:", str(error) or "file is too large")
        sys.exit(1)

    if command == "compress":
        print("Original size:", len(data), "bytes")
        print("Archive size: ", len(result), "bytes")
        if len(data) == 0:
            print("Saved: N/A")
        else:
            saved = 100 * (1 - len(result) / len(data))
            print(f"Saved: {saved:.2f}%")
    else:
        print("Restored", len(result), "bytes")


if __name__ == "__main__":
    main()