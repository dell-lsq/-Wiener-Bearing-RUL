"""Print a self-contained SVG for the fixed demo. No external packages."""
from bearing_rul.data import demo
from bearing_rul import predict


def chart():
    points = demo()
    r = predict(points, 1.2)
    k = r["change_time"]
    t, v = points[-1]
    x = lambda u: 82 + 6.1*u
    y = lambda h: 408 - 232*h
    line = lambda x1,y1,x2,y2,c,dash: (
        f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{c}" stroke-width="1.6" '
        f'stroke-dasharray="{dash}"/>')
    def text(x, y, s, size=15, fill="#34536a", anchor="start", weight=400):
        return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
                f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 482" '
        'font-family="Arial, sans-serif" role="img">',
        '<title>Synthetic bearing degradation and estimated remaining time</title>',
        '<rect width="1200" height="482" fill="#f6fafc" rx="20"/>',
        text(38, 47, "Wiener degradation  /  Synthetic example", 28, "#143854", weight=700),
        text(39, 77, "97 observations    •    shared diffusion    •    missing timestamps retained as gaps", 17),
        '<rect x="909" y="103" width="263" height="307" rx="18" fill="#103650"/>',
        text(934, 145, "MEAN REMAINING TIME", 15, "#b1d9e9", weight=700),
        text(932, 213, f'{r["rul_mean"]:.2f}', 62, "#ffffff", weight=700),
        text(934, 245, "arbitrary time units", 17, "#d9e7f3"),
        line(934, 275, 1144, 275, "#53758a", "none"),
        text(934, 313, "90% PLUG-IN INTERVAL", 15, "#b1d9e9", weight=700),
        text(934, 360, f'{r["rul_p05"]:.2f} – {r["rul_p95"]:.2f}', 30, "#71e2c8", weight=700),
    ]
    for h in (0, 0.3, 0.6, 0.9, 1.2):
        parts += [line(82,y(h),873,y(h),"#d2e0e8","none"), text(65,y(h)+5,f"{h:.1f}", 15, anchor="end")]
    for u in range(0,121,20):
        parts.append(text(x(u),433,u,15,anchor="middle"))
    parts += [text(82, 112, "HI", 16, weight=700), text(472,463,"Elapsed time",16,anchor="middle"),
              line(82,y(1.2),873,y(1.2),"#b84931","7 5"),
              text(130,119,"Threshold  1.20",16,"#a73f2b"),
              line(x(k),169,x(k),408,"#68809a","4 5"),
              text(x(k),157,f"Change at {k}",16,anchor="middle"),
              line(x(t),170,x(t),408,"#0b806e","4 5"),
              text(x(t)-10,167,"Now",16,"#067263","end"),
              line(x(t),y(v),x(t+r["rul_mean"]),y(1.2),"#087465","7 4")]
    for i,(u,h) in enumerate(points):
        if i and u-points[i-1][0] == 1:
            parts.append(line(x(u-1),y(points[i-1][1]),x(u),y(h),"#3176b5","none"))
        parts.append(f'<circle cx="{x(u)}" cy="{y(h)}" r="2.9" fill="#2367ac"/>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    print(chart())
