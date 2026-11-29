#include <ctype.h>
#include <stdio.h>

typedef struct {
	size_t bytes;
	size_t lines;
	size_t words;
} FileStats;

/* Count bytes, newline-terminated lines, and whitespace-separated words. */
int calculate_file_stats(const char *path, FileStats *stats)
{
	if (path == NULL || stats == NULL)
		return -1;

	FILE *file = fopen(path, "rb");
	if (file == NULL)
		return -1;

	stats->bytes = stats->lines = stats->words = 0;
	int in_word = 0;
	int ch;
	while ((ch = fgetc(file)) != EOF) {
		unsigned char c = (unsigned char)ch;
		++stats->bytes;
		if (c == '\n')
			++stats->lines;
		if (isspace(c)) {
			in_word = 0;
		} else if (!in_word) {
			++stats->words;
			in_word = 1;
		}
	}

	int failed = ferror(file);
	fclose(file);
	return failed ? -1 : 0;
}
