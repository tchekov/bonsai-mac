# make         builds ./calcurse from src/*.c
# make check   runs the tests in test/

CC = clang
CFLAGS = -std=c99 -Wall -D_POSIX_C_SOURCE=200809L -O1 -g
LDLIBS = -lncurses -lpthread -lm

OBJECTS = $(patsubst src/%.c,build/%.o,$(wildcard src/*.c))

calcurse: $(OBJECTS)
	$(CC) $(CFLAGS) -o $@ $(OBJECTS) $(LDLIBS)

build/%.o: src/%.c $(wildcard src/*.h) config.h
	@mkdir -p build
	$(CC) $(CFLAGS) -I. -c -o $@ $<

build/run-test: test/run-test.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $<

check: calcurse build/run-test
	@sh test/check.sh

clean:
	rm -rf build calcurse calcurse.dSYM

.PHONY: check clean
