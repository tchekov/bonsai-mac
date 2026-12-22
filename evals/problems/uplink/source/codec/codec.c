/* Packs a day file for the satellite link, and unpacks it again.
 *
 *     codec pack IN OUT
 *     codec unpack IN OUT
 *
 * A packed file is the size of the day file (4 bytes, lowest first), then its text
 * compressed with zlib. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <zlib.h>

typedef struct {
    unsigned char *data;
    size_t size;
} Buffer;

static void fail(const char *message)
{
    fprintf(stderr, "codec: %s\n", message);
    exit(1);
}

static Buffer new_buffer(size_t size)
{
    Buffer b = {malloc(size + 1), size};
    if (!b.data)
        fail("out of memory");
    return b;
}

static Buffer read_file(const char *path)
{
    FILE *f = fopen(path, "rb");
    if (!f || fseek(f, 0, SEEK_END) != 0)
        fail("cannot read the input file");
    Buffer b = new_buffer((size_t)ftell(f));
    rewind(f);
    if (fread(b.data, 1, b.size, f) != b.size)
        fail("cannot read the input file");
    fclose(f);
    return b;
}

static void write_file(const char *path, Buffer b)
{
    FILE *f = fopen(path, "wb");
    if (!f || fwrite(b.data, 1, b.size, f) != b.size || fclose(f) != 0)
        fail("cannot write the output file");
}

static Buffer pack(Buffer day)
{
    uLongf size = compressBound(day.size);
    Buffer out = new_buffer(4 + size);
    for (int i = 0; i < 4; i++)
        out.data[i] = (unsigned char)(day.size >> (8 * i));
    if (compress2(out.data + 4, &size, day.data, day.size, 9) != Z_OK)
        fail("cannot compress");
    out.size = 4 + size;
    return out;
}

static Buffer unpack(Buffer packed)
{
    if (packed.size < 4)
        fail("not a packed file");
    uLongf size = 0;
    for (int i = 0; i < 4; i++)
        size |= (uLongf)packed.data[i] << (8 * i);
    Buffer day = new_buffer(size);
    if (uncompress(day.data, &size, packed.data + 4, packed.size - 4) != Z_OK || size != day.size)
        fail("not a packed file");
    return day;
}

int main(int argc, char **argv)
{
    if (argc == 4 && strcmp(argv[1], "pack") == 0)
        write_file(argv[3], pack(read_file(argv[2])));
    else if (argc == 4 && strcmp(argv[1], "unpack") == 0)
        write_file(argv[3], unpack(read_file(argv[2])));
    else
        fail("usage: codec pack IN OUT | codec unpack IN OUT");
    return 0;
}
