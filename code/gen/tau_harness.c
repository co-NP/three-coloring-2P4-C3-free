/* Test harness: reads graph6 lines on stdin and prints tau_hit for TAUMIN (positive control for geng_tau3).
 * Author: Shahid Hussain */
#define TAUEXP
#include "critprune.c"
int main(void)
{
    char line[4096];
    graph g[MAXN * MAXM];
    while (fgets(line, sizeof line, stdin)) {
        int n = graphsize(line);
        stringtograph(line, g, 1);
        load(g, n);
        mask_t all = (n == 32) ? ~(mask_t)0 : (((mask_t)1 << n) - 1);
        printf("n=%d tau_exp>=%d: %d\n", n, TAUMIN, tau_hit(n, all));
    }
    return 0;
}
