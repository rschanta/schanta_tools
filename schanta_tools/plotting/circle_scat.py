import matplotlib.pyplot as plt
from matplotlib.patches import Circle

def circle_scat(ax, x, y, radius=None, diameter=None,
                        facecolor="C0", edgecolor="k", alpha=1.0,
                        linewidth=0.5, zorder=3,label=None):
    """
    Draw circles at (x, y) with true radius/diameter in data units.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axis to draw on.
    x, y : array-like
        Point coordinates.
    radius : float or array-like, optional
        Circle radius in data units. Ignored if `diameter` is given.
    diameter : float or array-like, optional
        Circle diameter in data units.
    facecolor, edgecolor, alpha, linewidth, zorder : styling options.

    Returns
    -------
    circles : list
        List of matplotlib.patches.Circle objects added to the plot.
    """
    import numpy as np
    x = np.asarray(x)
    y = np.asarray(y)
    n = len(x)

    if diameter is not None:
        radius = np.asarray(diameter) / 2.0
    elif radius is None:
        raise ValueError("Must specify either radius or diameter")

    # broadcast to length of points
    if np.isscalar(radius):
        radius = np.full(n, radius)

    circles = []
    for i, (xi, yi, ri) in enumerate(zip(x, y, radius)):
        c = Circle(
            (xi, yi), ri,
            facecolor=facecolor,
            edgecolor=edgecolor,
            linewidth=linewidth,
            alpha=alpha,
            zorder=zorder,
            label=label if i == 0 else None  # <-- only first gets label
        )
        ax.add_patch(c)
        circles.append(c)

    # Update data limits and aspect
    #ax.autoscale_view()
    #ax.set_aspect('equal', adjustable='datalim')

    return circles
