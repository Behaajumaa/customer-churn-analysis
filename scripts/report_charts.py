"""Charts for the Project 02 report (palette: 810B38 wine, 541A1A brown, DCC3AA sand, F1E2D1 cream).
Usage: python report_charts.py clean/customers_clean.csv out/charts"""
import sys, os, pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, squarify
from matplotlib.colors import LinearSegmentedColormap
W, B, S, C, INK = '#810B38', '#541A1A', '#DCC3AA', '#F1E2D1', '#2B1414'
d = pd.read_csv(sys.argv[1], keep_default_na=False); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': S, 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': 'white', 'axes.facecolor': 'white'})
cmap = LinearSegmentedColormap.from_list('wine', [C, S, W, B])
def save(fig, n): fig.tight_layout(); fig.savefig(f'{out}/{n}.png', dpi=160); plt.close(fig)

# 1 tenure curve
t = d.groupby('Tenure in Months').Churned.mean() * 100
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.fill_between(t.index, t.values, color=S, alpha=.6); ax.plot(t.index, t.values, color=W, lw=2)
ax.axvspan(0, 12, color=W, alpha=.06); ax.text(6, 92, 'First year:\n55% of all churn', ha='center', color=W, fontsize=9, va='top')
ax.set_xlabel('Tenure (months)'); ax.set_ylabel('Churn rate %'); ax.set_xlim(1, 72); ax.set_ylim(0, 100)
ax.set_title('Churn rate falls steeply with tenure', loc='left', fontweight='bold', color=INK); save(fig, '1_tenure_curve')

# 2 heatmap contract x internet
h = d.pivot_table(index='Contract', columns='Internet Type', values='Churned', aggfunc='mean') * 100
h = h.loc[['Month-to-Month', 'One Year', 'Two Year'], ['Fiber Optic', 'Cable', 'DSL', 'No Internet']]
fig, ax = plt.subplots(figsize=(6.4, 3)); im = ax.imshow(h.values, cmap=cmap, vmin=0, vmax=60)
ax.set_xticks(range(4), h.columns); ax.set_yticks(range(3), h.index); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
for i in range(3):
    for j in range(4):
        v = h.values[i, j]; ax.text(j, i, f'{v:.0f}%', ha='center', va='center', color='white' if v > 30 else INK, fontweight='bold')
ax.set_title('Churn rate by contract and internet type', loc='left', fontweight='bold', color=INK); save(fig, '2_heatmap')

# 3 treemap of churn reasons
ch = d[d.Churned == 1]; cat = ch['Churn Category'].value_counts()
fig, ax = plt.subplots(figsize=(7, 3.6))
cols = [W, B, '#A8475F', '#B98E73', S][:len(cat)]
squarify.plot(sizes=cat.values, label=[f'{k}\n{v:,} ({v/len(ch):.0%})' for k, v in cat.items()], color=cols, ax=ax,
              text_kwargs={'color': 'white', 'fontweight': 'bold', 'fontsize': 10}, pad=False, edgecolor='white', linewidth=2)
ax.axis('off'); ax.set_title('Why customers leave (churn category)', loc='left', fontweight='bold', color=INK); save(fig, '3_treemap')

# 4 map – zip-level points, sized by customers, coloured by churn rate
z = d.groupby('Zip Code').agg(lat=('Latitude', 'mean'), lon=('Longitude', 'mean'), n=('Churned', 'size'), r=('Churned', 'mean'))
fig, ax = plt.subplots(figsize=(5.6, 6))
ax.scatter(z.lon, z.lat, s=z.n * 3, c=z.r * 100, cmap=cmap, vmin=0, vmax=100, alpha=.8, edgecolor='none')
sd = d[d.City == 'San Diego']; ax.annotate('San Diego\n65% churn', (sd.Longitude.mean(), sd.Latitude.mean()), (-121.5, 32.9),
                                         arrowprops=dict(arrowstyle='-', color=W), color=W, fontweight='bold')
ax.set_aspect(1.15); ax.axis('off')
ax.set_title('Churn rate by zip code, California', loc='left', fontweight='bold', color=INK); save(fig, '4_map')

# 5 scatter tenure vs monthly charge
smp = d[d['Customer Status'] != 'Joined'].sample(1800, random_state=7)
fig, ax = plt.subplots(figsize=(7, 3.6))
for st, col, a in [('Stayed', S, .55), ('Churned', W, .6)]:
    s = smp[smp['Customer Status'] == st]; ax.scatter(s['Tenure in Months'], s['Monthly Charge'], s=9, color=col, alpha=a, label=st)
ax.set_xlabel('Tenure (months)'); ax.set_ylabel('Monthly charge ($)'); ax.legend(frameon=False, loc='lower right', markerscale=3)
ax.set_title('Churners: short tenure, high monthly bills', loc='left', fontweight='bold', color=INK); save(fig, '5_scatter')

# 6 offers – churn rate lollipop
o = d.groupby('Offer').Churned.mean().mul(100).sort_values()
fig, ax = plt.subplots(figsize=(6.4, 3)); ax.hlines(o.index, 0, o.values, color=S, lw=3)
ax.scatter(o.values, o.index, color=[W if v > 40 else B for v in o.values], s=70, zorder=3)
for k, v in o.items(): ax.text(v + 1.5, k, f'{v:.0f}%', va='center', color=INK, fontsize=9)
ax.set_xlim(0, 62); ax.set_xlabel('Churn rate %')
ax.set_title('Churn rate by last accepted offer', loc='left', fontweight='bold', color=INK); save(fig, '6_offers')
print('charts saved')
