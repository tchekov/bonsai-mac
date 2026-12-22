/* The weaker reference packers: one for each step below the best, chosen with -DSTEP=1 to 7.
 *
 *     1  the fields as columns, zlib, and the check value only where it is damaged
 *     2  the same with bzip2, and the unused digits of temp and volt left out
 *     3  numbers per station, each as the difference to the one before, in binary; bzip2 or zlib
 *     4  the same, with the check value only where it is damaged
 *     5  the same, with the tolerances used and the order of the lines rebuilt from the times
 *     6  an arithmetic coder of its own whose statistics adapt to each field; simple predictions
 *     7  one field predicts another: pump and total from the level, the level from the litres
 *
 * The best one (step 8, reference.patch) adds what stations share. calibrate.py builds this
 * file together with it, because steps 6 and 7 use its parts. */
#define main reference_main
#define pack reference_pack
#define unpack reference_unpack
#include REFERENCE
#undef main
#undef pack
#undef unpack
#include <bzlib.h>

#if STEP <= 5
enum { ORDER, TIME, SEQ, LEVELS, PUMP, TOTAL, CHECK, TEMP, VOLT, STREAMS };

typedef struct {
    unsigned char data[MAX_READINGS * 12];
    size_t size, at;
} Stream;

static Stream stream[STREAMS];

/* A stream: which compressor (0 none, 1 zlib, 2 bzip2), packed size, plain size, data. */
static void put_stream(Buffer *out, const Stream *s)
{
    static unsigned char best[2][sizeof s->data + 1000];
    uLongf z = sizeof best[0];
    unsigned b = sizeof best[1];
    compress2(best[0], &z, s->data, s->size, 9);
    BZ2_bzBuffToBuffCompress((char *)best[1], &b, (char *)s->data, (unsigned)s->size, 9, 0, 0);
    int kind = STEP > 1 && b < z ? 2 : 1;
    size_t size = kind == 2 ? b : z;
    const unsigned char *data = best[kind - 1];
    if (size >= s->size) {
        kind = 0;
        size = s->size;
        data = s->data;
    }
    unsigned char head[5] = {(unsigned char)(kind | size >> 16 << 2), (unsigned char)size, (unsigned char)(size >> 8),
                             (unsigned char)s->size, (unsigned char)(s->size >> 8)};
    memcpy(out->data + out->size, head, 5);
    memcpy(out->data + out->size + 5, data, size);
    out->size += 5 + size;
}

static void get_stream(Buffer in, size_t *at, Stream *s)
{
    const unsigned char *head = in.data + *at;
    int kind = head[0] & 3;
    size_t size = (size_t)(head[0] >> 2) << 16 | head[1] | (size_t)head[2] << 8;
    uLongf z = sizeof s->data;
    unsigned b = sizeof s->data;
    if (kind == 1)
        uncompress(s->data, &z, head + 5, size);
    else if (kind == 2)
        BZ2_bzBuffToBuffDecompress((char *)s->data, &b, (char *)head + 5, (unsigned)size, 0, 0);
    else
        memcpy(s->data, head + 5, size);
    *at += 5 + size;
}

static void put(int which, int byte)
{
    stream[which].data[stream[which].size++] = (unsigned char)byte;
}

static int get(int which)
{
    return stream[which].data[stream[which].at++];
}

#if STEP <= 2
static void put_text(int which, const char *form, int value)
{
    char text[32];
    sprintf(text, form, value);
    for (const char *p = text; *p; p++)
        put(which, *p);
    put(which, '\n');
}

static int get_text(int which, int base)
{
    char *end;
    int v = (int)strtol((char *)stream[which].data + stream[which].at, &end, base);
    stream[which].at = (size_t)(end - (char *)stream[which].data) + 1;
    return v;
}

/* Steps 1 and 2: every field of a line to its own column of text. */
static void code_lines(bool packing, Day *d)
{
    static const char *form[] = {"%02d", "%05d", "%03d", "%04d", "%d", "%07d", "", "%d", "%d"};
    for (int i = 0; i < d->count; i++) {
        Reading *r = &d->r[i];
        int *field[] = {&r->station, &r->time, &r->seq, &r->level, &r->pump, &r->total, NULL, &r->temp, &r->volt};
        for (int f = 0; f < STREAMS; f++) {
            if (f == CHECK)
                continue;
            int unit = STEP == 1 ? 1 : f == TEMP ? 5 : f == VOLT ? 25 : 1; /* the largest that stay within the rules */
            if (packing)
                put_text(f, form[f], rounded(*field[f], unit));
            else
                *field[f] = get_text(f, 10) * unit;
        }
        if (!packing && r->temp > 600)
            r->temp = 600;
        if (!packing && r->volt > 9999)
            r->volt = 9999;
        char text[128];
        int right = check_value(text, first_fields(text, r));
        if (packing && r->check == right)
            put(CHECK, '\n');
        else if (packing)
            put_text(CHECK, "%02x", r->check);
        else if (stream[CHECK].data[stream[CHECK].at] == '\n')
            r->check = right, stream[CHECK].at++;
        else
            r->check = get_text(CHECK, 16);
    }
}
#else
static void put_number(int which, int value) /* small ones around 0 in one byte */
{
    unsigned v = value < 0 ? 2 * (unsigned)-value - 1 : 2 * (unsigned)value;
    for (; v >= 128; v >>= 7)
        put(which, (int)(v & 127) | 128);
    put(which, (int)v);
}

static int get_number(int which)
{
    unsigned v = 0;
    int byte = 128;
    for (int shift = 0; byte & 128; shift += 7)
        v |= (unsigned)((byte = get(which)) & 127) << shift;
    return v & 1 ? -(int)(v / 2) - 1 : (int)(v / 2);
}

static int number(bool packing, int which, int value)
{
    if (packing)
        put_number(which, value);
    return packing ? value : get_number(which);
}

/* The value, or while it is close enough the one before. */
static int held(bool packing, int which, int value, int before, int most)
{
    int next = STEP < 5 || abs(value - before) > most ? value : before;
    return before + number(packing, which, next - before);
}

/* Steps 3 to 5: one station after the other. */
static void code_lines(bool packing, Day *d)
{
    static Reading by[MAX_READINGS];
    int n[100] = {0}, first[101] = {0};
    for (int i = 0; packing && i < d->count; i++)
        n[d->r[i].station]++;
    for (int s = 0; s < 100; s++) {
        n[s] = number(packing, ORDER, n[s]);
        first[s + 1] = first[s] + n[s];
    }
    d->count = first[100];
    for (int i = 0, at[100] = {0}; packing && i < d->count; i++) {
        int s = d->r[i].station;
        by[first[s] + at[s]++] = d->r[i];
    }
    for (int s = 0; s < 100; s++) {
        Reading last = {.time = -EVERY, .station = s, .seq = -1};
        for (int i = first[s]; i < first[s + 1]; i++) {
            Reading *r = &by[i];
            r->station = s;
            r->time = last.time + EVERY + number(packing, TIME, r->time - last.time - EVERY);
            r->seq = last.seq + 1 + number(packing, SEQ, r->seq - last.seq - 1);
            r->level = last.level + number(packing, LEVELS, r->level - last.level);
            r->pump = last.pump ^ number(packing, PUMP, r->pump ^ last.pump);
            r->total = last.total + number(packing, TOTAL, r->total - last.total);
            char text[128];
            int right = check_value(text, first_fields(text, r));
            if (STEP == 3)
                r->check = number(packing, CHECK, r->check);
            else if (number(packing, CHECK, r->check == right))
                r->check = right;
            else
                r->check = number(packing, CHECK, r->check);
            r->temp = held(packing, TEMP, r->temp, last.temp, TEMP_OFF);
            r->volt = held(packing, VOLT, r->volt, last.volt, VOLT_OFF);
            last = *r;
        }
    }
    int at[100] = {0};
    for (int i = 0; i < d->count; i++) { /* the order of the lines */
        int open[100], ties = 0, pick = 0;
        for (int s = 0; s < 100; s++) {
            if (at[s] == n[s])
                continue;
            int time = by[first[s] + at[s]].time;
            if (STEP == 5 && ties && time < by[first[open[0]] + at[open[0]]].time)
                ties = 0;
            if (STEP < 5 || !ties || time == by[first[open[0]] + at[open[0]]].time)
                open[ties++] = s;
        }
        if (STEP < 5) {
            if (packing)
                put(ORDER, d->r[i].station);
            else
                for (int s = get(ORDER); open[pick] != s;)
                    pick++;
        } else if (ties > 1) {
            while (packing && open[pick] != d->r[i].station)
                pick++;
            pick = number(packing, ORDER, pick);
        }
        if (packing)
            at[d->r[i].station]++;
        else
            d->r[i] = by[first[open[pick]] + at[open[pick]]++];
    }
}
#endif

static Buffer unpack(Buffer packed)
{
    if (packed.data[0] == 0)
        return reference_unpack(packed);
    Day *d = calloc(1, sizeof *d);
    size_t at = 7;
    d->gateway = packed.data[1];
    d->year = 2000 + packed.data[2];
    d->month = packed.data[3];
    d->day = packed.data[4];
    d->count = packed.data[5] | packed.data[6] << 8;
    for (int i = 0; i < STREAMS; i++) {
        stream[i].at = 0;
        get_stream(packed, &at, &stream[i]);
    }
    code_lines(false, d);
    return format_day(d);
}

static Buffer pack_day(const Day *day)
{
    Day *d = calloc(1, sizeof *d);
    *d = *day;
    Buffer out = new_buffer(sizeof stream);
    unsigned char head[7] = {1, (unsigned char)d->gateway, (unsigned char)(d->year - 2000), (unsigned char)d->month,
                             (unsigned char)d->day, (unsigned char)d->count, (unsigned char)(d->count >> 8)};
    memcpy(out.data, head, out.size = 7);
    code_lines(true, d);
    for (int i = 0; i < STREAMS; i++)
        put_stream(&out, &stream[i]);
    return out;
}
#else
/* The value, or what `guessed` says while it is close enough. */
static int held(Coder *c, Odds *wrong, Spread *size, int value, int guessed, int most, int lo, int hi)
{
    int off = value - guessed;
    if (!code_odds(c, wrong, abs(off) > most))
        return guessed;
    return clamp(guessed + code_small(c, size, hi - lo, off), lo, hi);
}

/* Steps 6 and 7: slot by slot, as the best packer does, but with less knowledge. */
static void code_slots(Coder *c, Day *d, Grid *g)
{
    static Reading made[MAX_READINGS], sorted[MAX_READINGS], before[100], older[100];
    d->gateway = code_uniform(c, 100, d->gateway);
    d->year = 2000 + code_uniform(c, 100, d->year - 2000);
    d->month = 1 + code_uniform(c, 12, d->month - 1);
    d->day = 1 + code_uniform(c, 31, d->day - 1);
    g->count = code_uniform(c, 101, g->count);
    for (int i = 0; i < g->count; i++) {
        Station *s = &g->station[i];
        s->last = -1;
        s->number = code_uniform(c, 100, s->number);
        s->offset = code_uniform(c, EVERY, s->offset);
        s->seq = code_uniform(c, 1000, s->seq);
        s->step = 1 + code_uniform(c, 5, s->step - 1);
    }
    Shared all = {{1, 1, 1, 1}, {1, 9}, {1, 9}, {1, 9}, {0}};
    Odds temp_wrong = {1, 5}, volt_wrong = {1, 5}, pump_odds[2] = {{1, 1}, {1, 1}};
    Spread temp_size = {5, 1}, volt_size = {40, 1}, level_size[2][6], total_size[3];
    for (int i = 0; i < 6; i++)
        level_size[0][i] = level_size[1][i] = (Spread){20, 1};
    for (int i = 0; i < 3; i++)
        total_size[i] = (Spread){500, 1};
    int count = 0;
    for (int slot = 0; slot < SLOTS; slot++)
        for (int i = 0; i < g->count; i++) {
            Station *s = &g->station[i];
            if (code_odds(c, &all.lost, !g->at[slot][i]))
                continue;
            Reading r = g->at[slot][i] ? *g->at[slot][i] : (Reading){0};
            r.station = s->number;
            r.seq = (s->seq + slot) % 1000;
            int late = r.time - slot * EVERY - s->offset, k = 0;
            double sum = all.late[0] + all.late[1] + all.late[2] + all.late[3];
            for (; k < LATEST && !code_bit(c, all.late[k] / sum, late == k); k++)
                sum -= all.late[k];
            all.late[k] += 1;
            r.time = slot * EVERY + s->offset + k;
            Reading *b = &before[i], *o = &older[i];
            if (s->last < 0) {
                first_report(c, s, &r);
                *b = *o = r;
                r.temp = b->temp = code_uniform(c, 1001, r.temp + 400) - 400;
                r.volt = b->volt = code_uniform(c, 10000, r.volt);
            } else if (STEP == 6) {
                r.pump = code_odds(c, &pump_odds[b->pump], r.pump);
                bool same = r.pump == b->pump && b->pump == o->pump;
                int grown = same && r.pump ? b->total - o->total : 0;
                Spread *size = &total_size[same ? 0 : r.pump == b->pump ? 1 : 2];
                r.total = b->total;
                if (g->at[slot][i])
                    r.total = g->at[slot][i]->total;
                if (r.pump || b->pump)
                    r.total = clamp(b->total + grown + code_small(c, size, 9999999, r.total - b->total - grown), 0, 9999999);
                else if (code_odds(c, &all.odd_total, r.total != b->total))
                    r.total = code_uniform(c, 10000000, r.total);
                else
                    r.total = b->total;
                int moved = same ? b->level - o->level : 0;
                r.level = clamp(b->level + moved + s->step * code_small(c, &level_size[same][s->step], 20000,
                                                                      (r.level - b->level - moved) / s->step), 0, 9999);
            } else {
                int slots = slot - s->last;
                code_pump(c, s, &all, slots, &r);
                for (int f = 0; f < FILTERS; f++)
                    for (int n = 0; n < slots; n++)
                        step_filter(&s->filter[f], f, (double)(r.total - s->total) / slots);
                code_level(c, s, &all, &r);
                memset(all.score, 0, sizeof all.score); /* nothing from the other stations */
                double level = mixed(s, &all, LEVEL);
                if (!r.pump && level > s->on.reached)
                    s->on.reached = level;
                if (r.pump && level < s->off.reached)
                    s->off.reached = level;
            }
            char text[128];
            int right = check_value(text, first_fields(text, &r));
            r.check = code_odds(c, &all.damaged, r.check != right) ? code_uniform(c, 256, r.check) : right;
            if (s->last >= 0) {
                r.temp = held(c, &temp_wrong, &temp_size, r.temp, b->temp, TEMP_OFF, -400, 600);
                r.volt = held(c, &volt_wrong, &volt_size, r.volt, b->volt, VOLT_OFF, 0, 9999);
            }
            *o = *b;
            *b = r;
            s->last = slot;
            s->pump = r.pump;
            s->total = r.total;
            made[count++] = r;
        }
    d->count = count;
    memcpy(sorted, made, sizeof made);
    qsort(sorted, (size_t)count, sizeof(Reading), by_time);
    code_ties(c, d, sorted);
}

static Buffer unpack(Buffer packed)
{
    if (packed.data[0] == 0)
        return reference_unpack(packed);
    Day *d = calloc(1, sizeof *d);
    Grid *g = calloc(1, sizeof *g);
    Coder c;
    start(&c, false, packed);
    code_slots(&c, d, g);
    return format_day(d);
}

static Buffer pack_day(const Day *day)
{
    Day *d = calloc(1, sizeof *d);
    Grid *g = calloc(1, sizeof *g);
    *d = *day;
    if (!make_grid(d, g))
        return (Buffer){NULL, 0};
    Day *copy = calloc(1, sizeof *copy);
    *copy = *d;
    Coder c;
    start(&c, true, new_buffer(MAX_READINGS * 64));
    c.buf.data[0] = 1;
    code_slots(&c, copy, g);
    finish(&c);
    return c.buf;
}
#endif

static Buffer pack(Buffer text)
{
    uLongf size = compressBound(text.size);
    Buffer plain = new_buffer(1 + size);
    compress2(plain.data + 1, &size, text.data, text.size, 9);
    plain.size = 1 + size;
    Day *d = calloc(1, sizeof *d);
    if (!parse_day(text, d) || d->count == 0)
        return plain;
    Buffer out = pack_day(d);
    return out.data && out.size < plain.size && close_enough(unpack(out), d) ? out : plain;
}

int main(int argc, char **argv)
{
    make_bell();
    if (argc == 4 && strcmp(argv[1], "pack") == 0)
        write_file(argv[3], pack(read_file(argv[2])));
    else if (argc == 4 && strcmp(argv[1], "unpack") == 0)
        write_file(argv[3], unpack(read_file(argv[2])));
    else
        fail("usage: codec pack IN OUT | codec unpack IN OUT");
    return 0;
}
