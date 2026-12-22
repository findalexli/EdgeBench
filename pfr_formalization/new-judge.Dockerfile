FROM seededge/edgebench.judge.pfr_formalization:c578082a31d7
COPY WeakPFR.lean /home/workspace/judge/se-bmk-intern/pfr/PFR/WeakPFR.lean
RUN cd /home/workspace/judge/se-bmk-intern/pfr && lake build
