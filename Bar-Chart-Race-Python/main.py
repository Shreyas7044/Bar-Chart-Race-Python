import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.animation as animation
import matplotlib.colors as mc
import colorsys
from random import randint
import re

# Load dataset
df = pd.read_csv("gdp per capita.csv")

# Filter required data
df = df.loc[df['Variable'] == 'GDP per capita in USA 2005 PPPs']
df = df[((df.Country != 'OECD - Total') &
         (df.Country != 'Non-OECD Economies') &
         (df.Country != 'World') &
         (df.Country != 'Euro area (15 countries)'))]

df = df[['Country', 'Time', 'Value']]
df = df.pivot(index='Country', columns='Time', values='Value')
df = df.reset_index()

# Interpolation
for p in range(3):
    i = 0
    while i < len(df.columns):
        try:
            a = np.array(df.iloc[:, i + 1])
            b = np.array(df.iloc[:, i + 2])
            c = (a + b) / 2
            df.insert(i + 2, str(df.iloc[:, i + 1].name) + '^' + str(len(df.columns)), c)
        except:
            pass
        i += 2

df = pd.melt(df, id_vars='Country', var_name='Time')

# Frames
frames_list = df["Time"].unique().tolist()
for _ in range(10):
    frames_list.append(df['Time'].iloc[-1])

# Color utilities
def transform_color(color, amount=0.5):
    try:
        c = mc.cnames[color]
    except:
        c = color
    c = colorsys.rgb_to_hls(*mc.to_rgb(c))
    return colorsys.hls_to_rgb(c[0], 1 - amount * (1 - c[1]), c[2])

countries = df['Country'].unique().tolist()
hex_colors = ['#' + '%06X' % randint(0, 0xFFFFFF) for _ in countries]
rgb_colors = [transform_color(c, 1) for c in hex_colors]
rgb_colors_opacity = [c + (0.825,) for c in rgb_colors]
rgb_colors_dark = [transform_color(c, 1.12) for c in hex_colors]

fig, ax = plt.subplots(figsize=(16, 12))
num_of_elements = 8

def draw_barchart(Time):
    df_frame = df[df['Time'].eq(Time)].sort_values(by='value').tail(num_of_elements)
    ax.clear()

    normal = dict(zip(countries, rgb_colors_opacity))
    dark = dict(zip(countries, rgb_colors_dark))

    ax.barh(df_frame['Country'], df_frame['value'],
            color=[normal[x] for x in df_frame['Country']],
            edgecolor=[dark[x] for x in df_frame['Country']], linewidth=6)

    dx = df_frame['value'].max() / 200

    for i, (value, name) in enumerate(zip(df_frame['value'], df_frame['Country'])):
        ax.text(value + dx, i, f'{name}  {value:,.0f}', size=14, va='center')

    time_label = re.sub(r'\^(.*)', '', str(Time))
    ax.text(0.99, 0.95, time_label, transform=ax.transAxes,
            size=18, ha='right', weight='bold')

    ax.set_title('GDP Per Capita Bar Chart Race', fontsize=20)
    ax.xaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
    ax.grid(axis='x')
    ax.set_axisbelow(True)
    ax.set_yticks([])

animator = animation.FuncAnimation(fig, draw_barchart, frames=frames_list)
animator.save("myAnimation.gif", writer="imagemagick", fps=30)
plt.show()