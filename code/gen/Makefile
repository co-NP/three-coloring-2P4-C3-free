# Builds geng variants with the critprune hook.
# NAUTY must point at an unpacked, `make geng`-built nauty source tree.
NAUTY ?= vendor/nauty2_9_3
CC = gcc
CFLAGS = -O3 -march=native -I$(NAUTY) -DWORDSIZE=32 -DMAXN=WORDSIZE
OBJS = $(NAUTY)/gtoolsW.o $(NAUTY)/nautyW1.o $(NAUTY)/nautilW1.o \
       $(NAUTY)/naugraphW1.o $(NAUTY)/schreierW.o $(NAUTY)/naurng.o

all: geng_crit geng_crit_no2p4 geng_col geng_col_noc5

geng_crit: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_crit_no2p4: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DNO2P4FILTER -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_col: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCOLOURABLE -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

clean:
	rm -f geng_crit geng_crit_no2p4 geng_col

geng_col_noc5: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCOLOURABLE -DNOC5 -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_cand_noc5: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCANDIDATE -DNOC5 -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_clean: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCLEAN -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_gamma5: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCLEAN -DGAMMA5 -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_class: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCLASSALL -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_tau3: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCLEAN -DTAUEXP -DTAUMIN=3 -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

geng_tau2: critprune.c
	$(CC) $(CFLAGS) -DPRUNE=critprune -DCLEAN -DTAUEXP -DTAUMIN=2 -o $@ $(NAUTY)/geng.c critprune.c $(OBJS)

tau_harness: tau_harness.c critprune.c
	$(CC) $(CFLAGS) -DTAUMIN=3 -o $@ tau_harness.c $(OBJS)
