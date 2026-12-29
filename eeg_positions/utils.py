"""Functions to calculate and plot standard EEG electrode position systems."""

import numpy as np


def find_point_at_fraction(p1, p2, p3, frac):
    """Find a point on an arc spanned by three points.

    Given three points `p1`, `p2` and `p3` on a sphere with origin (0, 0, 0),
    find the coordinates of a `point` at a fraction `frac` of the overall
    distance on an arc spanning from `p1` over `p2` to `p3`. Given this
    assumption, for fractions of zero, `point` will equal `p1`; for fractions
    of one, `point` will equal `p3`; and for fractions of one half, `point`
    will be the middle of the arc, which equals `p2` only if `p2` is halfway
    between `p1` and `p3` [1]_.

    Parameters
    ----------
    p1, p2, p3 : tuple
        Each tuple containing x, y, z cartesian coordinates.
    frac : float
        Fraction of distance from `p1` to `p3` over `p2` at which
        to find coordinates of `point`.

    Returns
    -------
    point : tuple
        The x, y, z cartesian coordinates of the point at fraction,
        rounded to 4 decimals.

    Raises
    ------
    ValueError
        If `p1`, `p2`, `p3`, or `frac` contain NaN, infinity, or complex values,
        or if `p1`, `p2`, and `p3` are collinear or share coordinates.

    Notes
    -----
    The assumptions of this function require `p1`, `p2` and `p3` to be
    equidistant from the origin. They must not be collinear (i.e., all be
    along one line) and none of the points may be equal.

    References
    ----------
    .. [1] Nominal Animal
       (https://math.stackexchange.com/users/318422/nominal-animal),
       find intermediate points on small circle of a sphere,
       URL (version: 2018-06-02): https://math.stackexchange.com/q/2805204

    Examples
    --------
    >>> import numpy as np
    >>> p1 = (1., 0., 0.)
    >>> p2 = (0., 0., 1.)
    >>> p3 = (-1., 0., 0.)
    >>> np.array(find_point_at_fraction(p1, p2, p3, frac=0.))
    array([1., 0., 0.])
    >>> np.array(find_point_at_fraction(p1, p2, p3, frac=.5))
    array([0., 0., 1.])
    >>> np.array(find_point_at_fraction(p1, p2, p3, frac=1.))
    array([-1.,  0.,  0.])
    >>> np.array(find_point_at_fraction(p1, p2, p3, frac=.3))
    array([0.5878, 0.    , 0.809 ])

    """
    if any(
        np.iscomplexobj(v) or not np.all(np.isfinite(v)) for v in (p1, p2, p3, frac)
    ):
        raise ValueError(
            "`p1`, `p2`, `p3`, and `frac` must not contain NaN, infinity, "
            "or complex values."
        )

    # Unpack the point tuples
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    x3, y3, z3 = p3

    # Using the cross product, find unit normal vector (xn, yn, zn)
    # of the plane spanning the three points:
    x12 = x2 - x1
    y12 = y2 - y1
    z12 = z2 - z1
    x13 = x3 - x1
    y13 = y3 - y1
    z13 = z3 - z1

    xn = y12 * z13 - z12 * y13
    yn = z12 * x13 - x12 * z13
    zn = x12 * y13 - y12 * x13

    n_sq = xn**2 + yn**2 + zn**2
    n = np.sqrt(n_sq)

    if n <= 0.0:
        raise ValueError("Points are either collinear or share the same coordinates.")

    xn = xn / n
    yn = yn / n
    zn = zn / n

    # Use dot product to get signed distance from plane to origin
    # interchangeably use p1, p2, or p3 with normal vector
    d = xn * x1 + yn * y1 + zn * z1

    # At intersection of sphere and plane, we have a circle
    # with the following center:
    xc = d * xn
    yc = d * yn
    zc = d * zn

    # On very short rounded arcs, rounding noise perturbs point norms relative to the
    # chords, so d * n_hat is no longer equidistant from p1, p2, p3; use their planar
    # circumcenter instead.
    r1 = np.sqrt((x1 - xc) ** 2 + (y1 - yc) ** 2 + (z1 - zc) ** 2)
    r2 = np.sqrt((x2 - xc) ** 2 + (y2 - yc) ** 2 + (z2 - zc) ** 2)
    r3 = np.sqrt((x3 - xc) ** 2 + (y3 - yc) ** 2 + (z3 - zc) ** 2)
    # p1 and p3 are also close to each other on an almost closed circle, so use the
    # longest of the three chords.
    chord = max(
        np.linalg.norm(v)
        for v in ((x12, y12, z12), (x13, y13, z13), (x3 - x2, y3 - y2, z3 - z2))
    )
    if max(r1, r2, r3) - min(r1, r2, r3) > 1e-3 * chord:
        a = np.array([x12, y12, z12], dtype=float)
        b = np.array([x13, y13, z13], dtype=float)
        cross = np.array([xn * n, yn * n, zn * n], dtype=float)
        center = np.array([x1, y1, z1], dtype=float) + (
            np.dot(a, a) * np.cross(b, cross) + np.dot(b, b) * np.cross(cross, a)
        ) / (2.0 * n_sq)
        xc, yc, zc = float(center[0]), float(center[1]), float(center[2])

    # Construct a 2D coordinate system with the unit circle corresponding
    # to the above circle with first axis towards p1:
    # 2D U axis unit vector
    xu = x1 - xc
    yu = y1 - yc
    zu = z1 - zc

    # 2D V axis unit vector
    xv = yn * zu - zn * yu
    yv = zn * xu - xn * zu
    zv = xn * yu - yn * xu

    # Find theta, the positive plane angle towards p3 (x3, y3, z3).
    xt = x3 - xc
    yt = y3 - yc
    zt = z3 - zc

    thetau = xt * xu + yt * yu + zt * zu
    thetav = xt * xv + yt * yv + zt * zv
    theta = np.arctan2(thetav, thetau)

    if theta < 0.0:
        # Add 360 degrees, or 2*Pi in radians, to make it positive
        theta = theta + 2 * np.pi

    # The normal vector is built from p1, p2, p3 in this order, so positive angles
    # go from p1 over p2 to p3. The rounding of nearly collinear points can reverse
    # the normal vector. Then p2 comes after p3, and the arc runs the other way.
    # Below 180 degrees, p2 after p3 only means that rounding swapped the two.
    x2c = x2 - xc
    y2c = y2 - yc
    z2c = z2 - zc
    theta2 = np.arctan2(
        x2c * xv + y2c * yv + z2c * zv, x2c * xu + y2c * yu + z2c * zu
    ) % (2 * np.pi)
    if theta2 > max(theta, np.pi):
        theta = theta - 2 * np.pi

    # Now calculate coordinates at fraction
    x = xc + xu * np.cos(frac * theta) + xv * np.sin(frac * theta)
    y = yc + yu * np.cos(frac * theta) + yv * np.sin(frac * theta)
    z = zc + zu * np.cos(frac * theta) + zv * np.sin(frac * theta)

    # Round to 4 decimals and collect the points in tuple
    point = np.asarray((x, y, z))
    point = tuple(point.round(decimals=4))
    return point


def _add_points_along_contour(positions, contour):
    """Compute points along `contour` and add them to `positions`.

    The first, middle, and last point of `contour` must be in `positions` already.
    Points that are already in `positions` are not changed.

    Parameters
    ----------
    positions : dict
        Each key is a label, with a tuple value of (x, y, z)
        coordinates. Modified in place.
    contour : list of str
        Each entry in `contour` is the label of a point, and
        all points in `contour` are ordered. Must be of length
        17 or 21.

    """
    if len(contour) not in (17, 21):
        raise ValueError(f"contour must be of len 17 or 21 but is {len(contour)}")

    n_steps = len(contour) - 1
    p1, p2, p3 = (positions[contour[i]] for i in (0, n_steps // 2, n_steps))
    for i, label in enumerate(contour):
        if label not in positions:
            positions[label] = find_point_at_fraction(p1, p2, p3, frac=i / n_steps)


def _get_coords_on_circle(cx=0, cy=0, r=1, steps=180 / 20):
    """Get the cartesian coordinates [x,y] for a number of points on a circle.

    Assume that top of circle is 0 degrees.

    Parameters
    ----------
    cx, cy : int
        Coordinates (x and y) of origin of circle. Defaults
        to 0 for x and y.
    r : int
        Radius of circle, defaults to 1.
    steps : int
        Spacing between evenly spaced points on the
        circle in degrees. Defaults to 9 (360 degrees
        divided into 40 parts, i.e., 5 percent parts)

    Returns
    -------
    coords : list of list
        Nested list of points: ``[[x1, y1], [x2, y2], ...]``.

    """
    if isinstance(steps, bool) or steps <= 0 or steps != int(steps):
        raise ValueError("`steps` must be a positive integer.")
    steps = int(steps)

    coords = []
    for a in np.arange(0, 360, steps):
        x = cx + r * np.sin(np.deg2rad(a))
        y = cy + r * np.cos(np.deg2rad(a))
        coords.append([round(x, 5), round(y, 5)])

    return coords


def _stereographic_projection(x, y, z, scale=1.0):
    """Calculate the stereographic projection.

    Given a unit sphere with radius ``r = 1`` and center at
    the origin. Project the point ``p = (x, y, z)`` from the
    sphere's South pole ``(0, 0, -1)`` onto the plane through
    the sphere's equator (``z = 0``). The resulting point is
    ``p' = (x', y')``.

    ``x', y' = x / (1 + z), y / (1 + z)``

    Parameters
    ----------
    x, y, z : float
        Positions of electrodes on a unit sphere
    scale : float
        Determines the distance of the projection point
        from the origin of the sphere in terms of the radius.
        Defaults to 1.0, which is a point on the sphere.

    Returns
    -------
    x, y : float
        Positions of electrodes as projected onto a unit circle.

    """
    mu = 1.0 / (scale + z)
    x = x * mu
    y = y * mu
    return np.asarray(x), np.asarray(y)
