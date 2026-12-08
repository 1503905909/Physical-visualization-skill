import numpy as np
from scipy import stats

g1 = [84,79,74,73,72,70,69,68,68,67,66,66,65,65,64,64,64,63,62,61,61,60,60,59,58,57,56,56,56,55,
      54,53,53,51,50,50,50,49,49,48,47,46,45,45,44,43,42,41,40,39,38,37,36]
g2 = [77,74,68,67,66,65,65,64,63,62,62,61,60,60,59,58,57,56,55,54,53,52,51,50,49,48,48,47,46,46,
      45,44,43,43,42,41,40,39,38,38,37,37,36,36,35,35,33,32,30,30,25]

a = np.array(g1, float)
b = np.array(g2, float)
n1, n2 = len(a), len(b)

def desc(x):
    return dict(n=len(x), mean=x.mean(), sd=x.std(ddof=1), se=stats.sem(x),
                med=np.median(x), q1=np.percentile(x, 25), q3=np.percentile(x, 75),
                mn=x.min(), mx=x.max())

d1, d2 = desc(a), desc(b)
print("=== 描述统计")
for name, d in (("第一组", d1), ("第二组", d2)):
    print(f"{name}: n={d['n']}  M={d['mean']:.2f}  SD={d['sd']:.2f}  Mdn={d['med']:.1f}  "
          f"IQR={d['q1']:.0f}~{d['q3']:.0f}  范围 {d['mn']:.0f}~{d['mx']:.0f}")

print("\n=== 正态性 (Shapiro-Wilk)")
for name, x in (("第一组", a), ("第二组", b)):
    w, p = stats.shapiro(x)
    print(f"{name}: W={w:.4f}, p={p:.4f}", "→ 不拒绝正态" if p > .05 else "→ 偏离正态")

print("\n=== 方差齐性 (Levene, 中位数中心)")
lev = stats.levene(a, b, center='median')
print(f"W={lev.statistic:.4f}, p={lev.pvalue:.4f}", "→ 方差齐" if lev.pvalue > .05 else "→ 方差不齐")

print("\n=== 独立样本 t 检验（双尾）")
t_eq = stats.ttest_ind(a, b, equal_var=True)
t_wel = stats.ttest_ind(a, b, equal_var=False)
print(f"Student t: t={t_eq.statistic:.4f}, df={n1+n2-2}, p={t_eq.pvalue:.4g}")
print(f"Welch   t: t={t_wel.statistic:.4f}, df={stats.ttest_ind(a,b,equal_var=False).df:.2f}, p={t_wel.pvalue:.4g}")

# 均值差 + 95%CI
def ci_diff(x, y, equal_var=True, conf=.95):
    m1, m2 = x.mean(), y.mean()
    v1, v2 = x.var(ddof=1), y.var(ddof=1)
    n1_, n2_ = len(x), len(y)
    diff = m1 - m2
    if equal_var:
        sp2 = ((n1_-1)*v1 + (n2_-1)*v2) / (n1_+n2_-2)
        se = np.sqrt(sp2 * (1/n1_ + 1/n2_))
        df_ = n1_ + n2_ - 2
    else:
        se = np.sqrt(v1/n1_ + v2/n2_)
        df_ = (v1/n1_ + v2/n2_)**2 / ((v1/n1_)**2/(n1_-1) + (v2/n2_)**2/(n2_-1))
    tc = stats.t.ppf(1 - (1-conf)/2, df_)
    return diff, diff - tc*se, diff + tc*se, se, df_

diff, lo, hi, se, df_ = ci_diff(a, b, equal_var=True)
print(f"均值差 = {diff:.2f}  (95%CI {lo:.2f} ~ {hi:.2f})  SE={se:.3f}")

diff_w, lo_w, hi_w, se_w, df_w = ci_diff(a, b, equal_var=False)
print(f"Welch 均值差 = {diff_w:.2f}  (95%CI {lo_w:.2f} ~ {hi_w:.2f})  SE={se_w:.3f}, df={df_w:.2f}")

# Cohen's d
sp = np.sqrt(((n1-1)*a.var(ddof=1) + (n2-1)*b.var(ddof=1)) / (n1+n2-2))
d = diff / sp
print(f"Cohen's d = {d:.3f}")
# Hedges g
J = 1 - 3/(4*(n1+n2)-9)
print(f"Hedges g  = {d*J:.3f}")

print("\n=== Mann-Whitney U（双尾）")
u = stats.mannwhitneyu(a, b, alternative='two-sided')
print(f"U={u.statistic:.1f}, p={u.pvalue:.4g}")
r_rb = 1 - 2*u.statistic/(n1*n2)
print(f"秩二列相关 r_rb = {r_rb:.3f}")

print("\n=== 效应量/解读")
alpha = .05
pt = t_eq.pvalue
print(f"结论：{'差异显著' if pt < alpha else '差异不显著'} (α=0.05, 双尾 p={pt:.4g})")
