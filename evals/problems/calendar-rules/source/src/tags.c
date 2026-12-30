/*
 * Tags in descriptions, and what --mask hides of items tagged "private".
 */

#include <string.h>

#include "calcurse.h"

/*
 * --mask was given, and items tagged "private" are shown as busy. The second
 * is set only after loading, because filters must not see it.
 */
int mask_opt = 0, mask = 0;

/* Find the next tag at or after p; its name and length are returned, or NULL. */
static const char *next_tag(const char *p, size_t *len)
{
	const char *word;

	for (;;) {
		while (*p == ' ')
			p++;
		if (!*p)
			return NULL;
		word = p;
		while (*p && *p != ' ')
			p++;
		if (word[0] != '+' || word[1] < 'a' || word[1] > 'z')
			continue;
		*len = strspn(word + 1, "abcdefghijklmnopqrstuvwxyz0123456789-");
		if (word + 1 + *len == p)
			return word + 1;
	}
}

int has_tag(const char *mesg, const char *name)
{
	size_t len;

	while ((mesg = next_tag(mesg, &len))) {
		if (strlen(name) == len && !strncmp(mesg, name, len))
			return 1;
		mesg += len;
	}
	return 0;
}

/* Compare descriptions for sorting: masked ones count as "Busy" from the start. */
int mesg_cmp(char *a, char *b)
{
	return strcmp(mask_opt && has_tag(a, "private") ? "Busy" : a,
		      mask_opt && has_tag(b, "private") ? "Busy" : b);
}

static int is_masked(const char *mesg)
{
	return mask && has_tag(mesg, "private");
}

/* The description and the note as they may be shown. */
char *shown_mesg(char *mesg)
{
	return is_masked(mesg) ? "Busy" : mesg;
}

char *shown_note(char *mesg, char *note)
{
	return is_masked(mesg) ? NULL : note;
}

/* Return the tag names, each once, separated by commas, in an allocated string. */
char *tag_names(char *mesg)
{
	const char *p = shown_mesg(mesg), *q, *first = p;
	struct string s;
	size_t len, l;
	int n = 0;

	string_init(&s);
	while ((p = next_tag(p, &len))) {
		for (q = first; (q = next_tag(q, &l)) && q < p; q += l)
			if (l == len && !strncmp(p, q, len))
				break;
		if (q == p)
			string_catf(&s, "%s%.*s", n++ ? "," : "", (int)len, p);
		p += len;
	}
	return string_buf(&s);
}

/* Does the description have all tags of the filter? */
int filter_tags_match(struct item_filter *filter, const char *mesg)
{
	llist_item_t *i;

	LLIST_FOREACH(&filter->tags, i) {
		if (!has_tag(mesg, LLIST_GET_DATA(i)))
			return 0;
	}
	return 1;
}
