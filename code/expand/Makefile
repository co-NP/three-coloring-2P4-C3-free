# Adapted Jooken/Goedgebeur generator (arXiv 2512.12349) for (2P4,C3)-free graphs.
NAUTY ?= ../vendor/nauty2_9_3
CFLAGS = -std=gnu11 -march=native -O3 -I$(NAUTY) -DWORDSIZE=64 -DMAXN=WORDSIZE
expand: expand.c bitset.h splay.c read_graph/readGraph6.c
	gcc $(CFLAGS) -o $@ expand.c $(NAUTY)/planarity.c read_graph/readGraph6.c $(NAUTY)/nautyL1.a
clean:
	rm -f expand
