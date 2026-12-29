#include <u.h>
#include <libc.h>
#include "regexp.h"

void
regerror(char *s)
{
	char buf[132];

	snprint(buf, sizeof(buf), "regerror: %s\n", s);
	write(2, buf, strlen(buf));
	exits("regerr");
}
