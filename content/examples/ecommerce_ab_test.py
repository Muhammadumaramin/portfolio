"""Illustrative two-arm conversion experiment; no real customer data.
Tested with Python 3.11+, statsmodels 0.14.6 and SciPy 1.17.0.
Install dependencies: python -m pip install statsmodels==0.14.6 scipy==1.17.0
"""
from math import ceil, isclose, sqrt
from scipy.stats import chisquare, norm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import (
    proportion_effectsize, proportions_ztest, confint_proportions_2indep,
)

# Plan BEFORE observing outcomes: 4% baseline, 4.6% target, 80% power.
h = abs(proportion_effectsize(0.046, 0.04))
required = ceil(NormalIndPower().solve_power(
    effect_size=h, alpha=0.05, power=0.80, ratio=1,
    alternative="two-sided"))

# Hypothetical completed experiment: one binary outcome per assigned user.
n_a = n_b = 18_000
x_a, x_b = 720, 828
p_a, p_b = x_a / n_a, x_b / n_b
z, p_value = proportions_ztest(
    [x_b, x_a], [n_b, n_a], alternative="two-sided")
low, high = confint_proportions_2indep(
    x_b, n_b, x_a, n_a, compare="diff", method="newcomb", alpha=0.05)
srm_p = chisquare([n_a, n_b], f_exp=[18_000, 18_000]).pvalue

# Independent check of the pooled two-proportion z statistic.
pooled = (x_a + x_b) / (n_a + n_b)
z_manual = (p_b - p_a) / sqrt(pooled * (1 - pooled) * (1/n_a + 1/n_b))
assert isclose(z, z_manual, rel_tol=1e-12)
assert isclose(p_value, 2 * norm.sf(abs(z_manual)), rel_tol=1e-12)
assert n_a >= required and low < p_b-p_a < high
assert isclose((p_b-p_a)/p_a, 0.15)
print(f"Approximate required users per arm: {required:,}")
print(f"Conversion A: {p_a:.2%}; B: {p_b:.2%}")
print(f"Absolute lift: {100*(p_b-p_a):.2f} percentage points")
print(f"Relative lift: {(p_b-p_a)/p_a:.1%}")
print(f"z: {z:.4f}; two-sided p: {p_value:.6f}")
print(f"95% Newcombe CI, B-A: {100*low:.3f} to {100*high:.3f} percentage points")
print(f"Sample-ratio check p: {srm_p:.3f}")
