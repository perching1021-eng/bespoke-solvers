# Build with the SAME MPI the application uses (check: mpicc -show).
MPICC ?= mpicc
CFLAGS ?= -O2 -Wall -Wextra -fPIC

all: libmpicount.so test_mpicount

libmpicount.so: mpicount.c
	$(MPICC) $(CFLAGS) -shared -o $@ $< -lm

test_mpicount: test_mpicount.c
	$(MPICC) -O2 -o $@ $<

test: all
	python3 check_mpicount.py

# Which MPI functions does TARGET import that the shim misses? (default: OpenFOAM's libPstream.so, needs its bashrc sourced)
coverage: libmpicount.so
	bash coverage.sh $(TARGET)

clean:
	rm -f libmpicount.so test_mpicount
.PHONY: all test clean coverage
