/* Packs a day file for the satellite link, and unpacks it again.
 *
 *     codec pack IN OUT
 *     codec unpack IN OUT
 *
 * Every field of a reading is stored as the difference to the station's reading before,
 * and every field has a stream of its own, compressed with zlib. */
#include <stdbool.h>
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

/* ---- the day file ---------------------------------------------------------------- */

enum { MAX_READINGS = 4000, EVERY = 600 };

typedef struct {
    int time, station, seq, level, pump, total, check, temp, volt;
} Reading;

typedef struct {
    int gateway, year, month, day, count;
    Reading r[MAX_READINGS];
} Day;

/* The first six fields of a line; returns their length. */
static int first_fields(char *out, const Reading *r)
{
    return sprintf(out, "%02d:%02d:%02d;S%02d;%03d;%04d;%d;%07d", r->time / 3600, r->time / 60 % 60, r->time % 60,
                   r->station, r->seq, r->level, r->pump, r->total);
}

static Buffer format_day(const Day *d)
{
    Buffer out = new_buffer(64 + (size_t)d->count * 64);
    char *p = (char *)out.data;
    p += sprintf(p, "GWLOG;G%02d;%04d-%02d-%02d\n", d->gateway, d->year, d->month, d->day);
    for (int i = 0; i < d->count; i++) {
        const Reading *r = &d->r[i];
        p += first_fields(p, r);
        p += sprintf(p, ";%02x;%c%02d.%d;%d.%03d\n", r->check, r->temp < 0 ? '-' : '+', abs(r->temp) / 10,
                     abs(r->temp) % 10, r->volt / 1000, r->volt % 1000);
    }
    out.size = (size_t)(p - (char *)out.data);
    return out;
}

/* False if the text is anything but a day file in its usual form. */
static bool parse_day(Buffer text, Day *d)
{
    const char *p = (const char *)text.data;
    int used = 0;
    if (sscanf(p, "GWLOG;G%2d;%4d-%2d-%2d%n", &d->gateway, &d->year, &d->month, &d->day, &used) != 4)
        return false;
    for (p += used + 1, d->count = 0; p < (const char *)text.data + text.size; p += used + 1) {
        int h, m, s, whole, tenth, volts, thousandths;
        char sign;
        if (d->count == MAX_READINGS)
            return false;
        Reading *r = &d->r[d->count++];
        if (sscanf(p, "%2d:%2d:%2d;S%2d;%3d;%4d;%1d;%7d;%2x;%c%2d.%1d;%1d.%3d%n", &h, &m, &s, &r->station, &r->seq,
                   &r->level, &r->pump, &r->total, (unsigned *)&r->check, &sign, &whole, &tenth, &volts, &thousandths,
                   &used) != 14)
            return false;
        r->time = h * 3600 + m * 60 + s;
        r->temp = (sign == '-' ? -1 : 1) * (whole * 10 + tenth);
        r->volt = volts * 1000 + thousandths;
    }
    Buffer again = format_day(d);
    bool same = again.size == text.size && memcmp(again.data, text.data, text.size) == 0;
    free(again.data);
    return same;
}

/* ---- the packed file --------------------------------------------------------------- */

/* The fields are kept apart, each in a stream of its own that is compressed by itself. */
enum { ORDER, TIME, SEQ, LEVEL, PUMP, TOTAL, CHECK, TEMP, VOLT, STREAMS };

typedef struct {
    unsigned char data[MAX_READINGS * 12];
    size_t size, at;
} Stream;

static Stream stream[STREAMS];

/* A stream: how it is stored (0 as it is, 1 with zlib), packed size, plain size, data. */
static void put_stream(Buffer *out, const Stream *s)
{
    static unsigned char packed[sizeof s->data + 1000];
    uLongf size = sizeof packed;
    if (compress2(packed, &size, s->data, s->size, 9) != Z_OK)
        fail("cannot compress");
    int kind = size < s->size;
    if (!kind)
        size = s->size;
    unsigned char head[5] = {(unsigned char)(kind | size >> 16 << 1), (unsigned char)size, (unsigned char)(size >> 8),
                             (unsigned char)s->size, (unsigned char)(s->size >> 8)};
    memcpy(out->data + out->size, head, 5);
    memcpy(out->data + out->size + 5, kind ? packed : s->data, size);
    out->size += 5 + size;
}

static void get_stream(Buffer in, size_t *at, Stream *s)
{
    const unsigned char *head = in.data + *at;
    size_t size = (size_t)(head[0] >> 1) << 16 | head[1] | (size_t)head[2] << 8;
    uLongf plain = sizeof s->data;
    if (!(head[0] & 1))
        memcpy(s->data, head + 5, size);
    else if (uncompress(s->data, &plain, head + 5, size) != Z_OK)
        fail("not a packed file");
    *at += 5 + size;
}

/* Small numbers around 0 take one byte, larger ones up to five. */
static void put_number(int which, int value)
{
    Stream *s = &stream[which];
    unsigned v = value < 0 ? 2 * (unsigned)-value - 1 : 2 * (unsigned)value;
    for (; v >= 128; v >>= 7)
        s->data[s->size++] = (unsigned char)(v | 128);
    s->data[s->size++] = (unsigned char)v;
}

static int get_number(int which)
{
    Stream *s = &stream[which];
    unsigned v = 0, byte = 128;
    for (int shift = 0; byte & 128; shift += 7)
        v |= ((byte = s->data[s->at++]) & 127) << shift;
    return v & 1 ? -(int)(v / 2) - 1 : (int)(v / 2);
}

/* Packing writes the value, unpacking reads it; both return it. */
static int number(bool packing, int which, int value)
{
    if (packing)
        put_number(which, value);
    return packing ? value : get_number(which);
}

/* A reading as differences to the station's one before. */
static void code_reading(bool packing, Reading *r, const Reading *last)
{
    r->time = last->time + EVERY + number(packing, TIME, r->time - last->time - EVERY);
    r->seq = last->seq + 1 + number(packing, SEQ, r->seq - last->seq - 1);
    r->level = last->level + number(packing, LEVEL, r->level - last->level);
    r->pump = last->pump ^ number(packing, PUMP, r->pump ^ last->pump);
    r->total = last->total + number(packing, TOTAL, r->total - last->total);
    r->check = number(packing, CHECK, r->check);
    r->temp = last->temp + number(packing, TEMP, r->temp - last->temp);
    r->volt = last->volt + number(packing, VOLT, r->volt - last->volt);
}

/* All readings in the order of their lines. Before each one comes its station. */
static void code_day(bool packing, Day *d)
{
    Reading last[100];
    for (int s = 0; s < 100; s++)
        last[s] = (Reading){.time = -EVERY, .station = s, .seq = -1};
    for (int i = 0; i < d->count; i++) {
        Reading *r = &d->r[i];
        r->station = number(packing, ORDER, r->station);
        code_reading(packing, r, &last[r->station]);
        last[r->station] = *r;
    }
}

static Buffer pack(Buffer text)
{
    static Day d;
    if (!parse_day(text, &d))
        fail("not a day file");
    Buffer out = new_buffer(sizeof stream + 1000);
    unsigned char head[6] = {(unsigned char)d.gateway, (unsigned char)(d.year - 2000), (unsigned char)d.month,
                             (unsigned char)d.day, (unsigned char)d.count, (unsigned char)(d.count >> 8)};
    memcpy(out.data, head, out.size = sizeof head);
    code_day(true, &d);
    for (int i = 0; i < STREAMS; i++)
        put_stream(&out, &stream[i]);
    return out;
}

static Buffer unpack(Buffer packed)
{
    static Day d;
    size_t at = 6;
    if (packed.size < at)
        fail("not a packed file");
    d.gateway = packed.data[0];
    d.year = 2000 + packed.data[1];
    d.month = packed.data[2];
    d.day = packed.data[3];
    d.count = packed.data[4] | packed.data[5] << 8;
    for (int i = 0; i < STREAMS; i++)
        get_stream(packed, &at, &stream[i]);
    code_day(false, &d);
    return format_day(&d);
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
