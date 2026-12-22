CC = clang
CFLAGS = -std=c11 -O2 -Wall -Wextra
LDLIBS = -lz -lm

codec: codec.c
	$(CC) $(CFLAGS) -o $@ codec.c $(LDLIBS)

clean:
	rm -rf codec *.o *.dSYM

.PHONY: clean
