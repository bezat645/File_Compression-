1. How it works

The program counts how often each byte appears and makes one leaf for each distinct byte. The leaves go into a min-heap (heapq). We take out the two smallest nodes, join them under a new parent, and put the parent back until only the root is left. When two frequencies are equal, the node holding the smaller byte value comes out first. Going left adds a 0 to the code and going right adds a 1.

The archive stores the frequency table, so the decoder can rebuild exactly the same tree. It then reads the payload bit by bit, walking down the tree, and writes a byte each time it reaches a leaf.

2. Tree for BANANA

Frequencies: A = 3, B = 1, N = 2. First B and N are merged (weight 3). Then A and that new node are merged (weight 6). A goes on the left because 65 < 66.

            (6)
          0 /  \ 1
          A:3   (3)
              0 /  \ 1
              B:1   N:2

So A = 0, B = 10, N = 11. BANANA becomes 10 0 11 0 11 0, which is 9 bits, stored as 9B 00.

3. Why no code is a prefix of another

A code is the path from the root to a leaf. For one code to be the start of another, the first path would have to continue downward to reach the second one. That means passing through the first leaf, but a leaf has no children. So it cannot happen. This is why the decoder never needs separators between codes.

4. Test results

Each file was compressed, then decompressed in a separate run and compared byte by byte.

Test	Original	Archive	Saved	Restored file
Empty file	0	7	N/A	identical
1,000 x A	1,000	15	98.50%	identical
BANANA	6	24	-300.00%	identical
ABCD	4	28	-600.00%	identical
Bytes 0 to 255	256	1,691	-560.55%	identical
BANANA x 1,000	6,000	1,156	80.73%	identical

Sizes are in bytes. The three damaged archives (changed signature, removed table line, removed last payload byte) each gave an error and no output file was written.

5. Why the two BANANA tests save different amounts

The header is the cost. For one BANANA the header is 22 bytes and the payload is 2 bytes, so 24 bytes replace only 6. For 1,000 copies the header grows only to 31 bytes, because just the frequency numbers get longer, while the payload is 9,000 bits = 1,125 bytes instead of 6,000. The header becomes very small compared with the data, so we save 80.73%.

The same reason explains the bytes 0 to 255 test. Every byte appears once, so every code is 8 bits and nothing is gained, and we still pay for a large table.

6. Time and memory

Here n is the number of input bytes and k is the number of distinct bytes.

Step	Time
Count frequencies	O(n)
Sort bytes for the header	O(k log k)
Build the tree with a heap	O(k log k)
Make the code strings	O(k^2) in worst case
Encode or decode	O(n)

Encoding and decoding take one step per payload bit. Huffman coding is never worse than using 8 bits for every byte, so there are at most 8n bits. The code strings are O(k^2) only when the tree is one long chain. The total is O(n + k^2), and since k is at most 256 it behaves like O(n).

Extra memory: O(n + k^2). The program holds the whole input and output in memory (O(n)), the tree has 2k - 1 nodes (O(k)), and the code strings take O(k^2) in the worst case.

Choice of data structure: there are k - 1 merges. With a heap, each removal and insertion costs O(log k), so all merges cost O(k log k). With a sorted list, finding the place for the new parent means shifting items, O(k) each time, so O(k^2) in total. With an unsorted list we would search for the two smallest every time, also O(k^2). With k at most 256 the difference is small, but the heap is just as easy to write in Python.

7. Limitations

The whole file is read into memory, so very large files are a problem. Small files can get bigger because of the header